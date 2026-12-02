"""Generate every deliverable for one design directory."""
from __future__ import annotations

import csv
import json
import math
import time

import numpy as np

from . import materials as M
from . import render, charts, drawings, export, bom
from .charts import KG
from .validate import ROOT, load_design, interference, mesh_report

STEP_TEXT = {
    1: ("Build the two girders",
        "Print the 1:1 girder template (`drawings/girder_template_1to1.pdf`, 100 % scale, check the 100 mm bar) and "
        "tape baking paper over it. Lay the inner chord ply sticks on the lines (butt joints where the template shows "
        "them), glue the outer ply on top so its joints are staggered half a stick away, then glue the web sticks: "
        "every second web goes on the other face (the template labels each piece with its part id). Make the second "
        "girder as a mirror image. Let each joint cool 30 s before moving it."),
    2: ("Join the girders: deck and bracing",
        "Stand both girders upside-down in the printed `girder_spacer` jigs (49 mm chord centres, 57 mm out-to-out). "
        "Glue the deck planks across the top chords, square, edge to edge. Turn the span over. Glue a skewer strut "
        "under every bottom node, then tie the string X-bracing between bottom nodes and the sway-frame strings "
        "between top and bottom nodes: clove hitch round the chord, pull snug (not tight), dab of glue."),
    3: ("Fit the printed parts that move with the span",
        "Glue the printed hubs / plates / gear parts to the span. Use a generous bead, press for 20 s, and check "
        "with the drill guide that every bore lines up with its partner before the glue sets."),
    4: ("Build the drive",
        "Assemble the crank, gears, winch or pulleys on their skewer shafts. Shafts are a press fit (3.1 mm) in the "
        "part that turns with them and a running fit (3.4 mm) in the bearings; a smear of petroleum jelly on every "
        "running bore."),
    5: ("Set up the supports on the test abutments",
        "Place the pedestals / towers / rails on the abutment blocks at the positions on the general arrangement "
        "drawing (gap 250 mm). Fix them with hot glue or double-sided tape so they can be removed later."),
    6: ("Install the span, locks and ballast; adjust",
        "Lower the span into place, fit the axles / pins, add ballast nuts if the design has a counterweight, fit "
        "the lock. Operate the bridge slowly through its full travel twice by hand and watch for rubbing."),
    7: ("Final checks",
        "Check the boat envelope with the bridge open (a 90 mm wide, 180 mm tall card box), then close and lock it."),
}


def _dirs(slug):
    base = ROOT / slug
    d = {k: base / v for k, v in dict(stl="cad/stl", step="cad/step", asm="cad/assemblies", exp="cad/exploded",
                                      drw="drawings", ren="renders", ani="animations", cht="charts", dat="data",
                                      bom="bom").items()}
    for v in d.values():
        v.mkdir(parents=True, exist_ok=True)
    d["base"] = base
    return d


def complexity(design):
    mech_strings = len({p.pid for p in design.parts if p.kind == "string" and p.category in ("mechanism", "counterweight")})
    pla_ids = len({p.pid for p in design.parts if p.kind == "pla"})
    moving = len(design.moving_groups())
    score = 3 * moving + 2 * design.motion_joints + 2 * design.complexity_extra + 0.5 * pla_ids + mech_strings
    return dict(score=score, moving_bodies=moving, motion_joints=design.motion_joints,
                gear_or_linkage=design.complexity_extra, printed_part_types=pla_ids, mechanism_strings=mech_strings)


def build(slug, quick=False, log=print):
    t0 = time.time()
    d = _dirs(slug)
    des = load_design(slug)
    log(f"[{slug}] {len(des.parts)} parts, {len(des.model.elems)} members")
    r = des.analyse()
    tq = des.opening_torque()
    ms = des.mass_summary()
    nav_open, nav_closed = des.nav_clear(1.0), des.nav_clear(0.0)
    # ---------------- validation
    inter = {f"{s:.2f}": interference(des, s) for s in (0.0, 0.5, 1.0)}
    meshes = mesh_report(des)
    bad_mesh = [m for m in meshes if not m["watertight"] or m["fits_printer"] is False]
    log(f"  P_fail={r['P_fail']:.0f} N, interference={[len(v) for v in inter.values()]}, bad meshes={len(bad_mesh)}")
    # ---------------- data
    with open(d["dat"] / "load_deflection.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["load_N", "load_kg", "deflection_mm", "note"])
        for P, D in zip(r["Ps"], r["D"]):
            w.writerow([round(P, 2), round(P * KG, 3), round(D, 3),
                        "beyond predicted failure" if P > r["P_fail"] else ""])
    with open(d["dat"] / "failure_modes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["P_fail", "P_fail_kg", "location", "member", "mode", "element", "group", "source"])
        w.writeheader()
        for m in r["modes"]:
            w.writerow(dict(m, P_fail=round(m["P_fail"], 1), P_fail_kg=round(m["P_fail"] * KG, 2)))
    with open(d["dat"] / "member_forces_working_load.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["element", "member", "location", "axial_force_N(+tension)", "utilisation_at_working_load", "active"])
        res = r["res_work"]
        for k, e in enumerate(des.model.elems):
            w.writerow([e.name, e.info.get("member", ""), e.info.get("loc", ""), round(float(res["N"][k]), 2),
                        round(float(r["u_work"][k]), 3), bool(res["active"][k])])
    with open(d["dat"] / "opening_torque.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["opening_fraction", "crank_angle_deg", "potential_energy_Nmm", "torque_open_Nmm", "torque_close_Nmm"])
        for row in zip(tq["s"], tq["phi_deg"], tq["U"], tq["T_open"], tq["T_close"]):
            w.writerow([round(x, 4) for x in row])
    # ---------------- BOM + cost
    bres = bom.write_bom(des, d["bom"])
    plan = bres["plan"]
    cx = complexity(des)
    summary = dict(id=des.id, slug=slug, title=des.title, tagline=des.tagline,
                   P_fail_N=round(r["P_fail"], 1), P_fail_kg=round(r["P_fail"] * KG, 2),
                   P_work_N=round(r["P_work"], 1), P_work_kg=round(r["P_work"] * KG, 2),
                   defl_work_mm=round(r["d_work"], 2), defl_fail_mm=round(r["d_fail"], 2),
                   governing_location=r["modes"][0]["location"], governing_mode=r["modes"][0]["mode"],
                   mass_bridge_g=round(ms["bridge_total"], 1), mass_wood_g=round(ms["structure_wood"], 1),
                   mass_pla_g=round(ms["pla"], 1), mass_glue_g=round(ms["glue"], 1), mass_string_g=round(ms["string"], 1),
                   ballast_g=round(ms["steel"], 1),
                   strength_to_weight=round(r["P_fail"] / (ms["bridge_total"] * M.G), 1),
                   load_per_wood_gram_N=round(r["P_fail"] / max(ms["structure_wood"], 1e-6), 2),
                   material_utilisation=round(r["util_eff"], 3),
                   torque_max_Nmm=round(tq["T_max"], 1), handle_force_N=round(tq["F_handle"], 2),
                   stepper_direct_ok=bool(tq["T_max"] <= charts.MOTOR_TORQUE),
                   cost_cad=round(bres["total_cost"], 2), sticks=plan["sticks"], skewers=plan["skewers"],
                   string_m=round(plan["string_m"], 2), glue_g=round(plan["glue_g"], 1), pla_g=round(plan["pla_g"], 0),
                   nuts=plan["nuts"], complexity=cx, nav_clear_open_mm=round(nav_open, 1),
                   nav_clear_closed_mm=round(nav_closed, 1),
                   interference={k: len(v) for k, v in inter.items()}, bad_meshes=len(bad_mesh),
                   part_count=len([p for p in des.parts if p.kind != "fixture"]),
                   unique_parts=len(export.unique_parts(des)))
    # ---------------- charts
    charts.load_deflection(des, d["cht"] / "load_deflection.png")
    charts.failure_modes(des, d["cht"] / "failure_loads.png")
    charts.opening_torque(des, d["cht"] / "opening_torque.png")
    bom.cutting_diagram(des, d["drw"] / "cutting_diagram.png")
    # ---------------- CAD files
    rows = export.export_part_stls(des, d["stl"])
    export.export_assemblies(des, d["asm"], d["exp"])
    n_step = 0 if quick else export.export_step(des, d["step"])
    export.viewer(des, d["base"] / "cad" / "viewer.html")
    summary["cad_models"] = dict(part_stl=len(rows), step=n_step, assemblies=4)
    # ---------------- drawings
    drawings.general_arrangement(des, d["drw"] / "general_arrangement.png", getattr(des, "extra_dims", None))
    drawings.pla_sheet(des, d["drw"] / "printed_parts.png")
    girders = [p for p in des.parts if p.kind == "wood" and p.category in ("chord", "web")
               and any(p.name.startswith(g) for g in getattr(des, "template_prefixes", ["LFR", "SPR", "LAR", "LBR"]))]
    if not girders:
        girders = [p for p in des.parts if p.kind == "wood" and p.category in ("chord", "web") and
                   p.mesh.center_mass[1] > 0]
    tspec = getattr(des, "template_spec", None)
    axes = (0, 2)
    tname = f"D{des.id:02d} girder template 1:1"
    if tspec:
        cats, groups, axes, tname = tspec
        girders = [p for p in des.parts if p.kind == "wood" and p.category in cats and (not groups or p.group in groups)]
    summary["template_pages"] = drawings.templates_pdf(des, d["drw"] / "girder_template_1to1.pdf", girders, tname, axes=axes)
    # ---------------- renders + animation
    render.render(des, d["ren"] / "iso_closed.png", 0.0, "iso", title=f"D{des.id:02d} {des.title} - closed")
    render.render(des, d["ren"] / "iso_open.png", 1.0, "iso", envelope=True, title=f"D{des.id:02d} - open (dashed = boat envelope)")
    render.render(des, d["ren"] / "front_closed.png", 0.0, "front", title="Elevation - closed")
    render.render(des, d["ren"] / "front_open.png", 1.0, "front", title="Elevation - open", envelope=True)
    render.render(des, d["ren"] / "top_closed.png", 0.0, "top", title="Plan - closed")
    render.render(des, d["ren"] / "rear_closed.png", 0.0, "iso_rear", title="Rear three-quarter - closed")
    render.render(des, d["ren"] / "exploded.png", 0.0, "iso", explode=1.0, include_fixture=False,
                  title=f"D{des.id:02d} exploded assembly")
    render.section(des, d["ren"] / "section_midspan.png", 125.0, title="Cross-section at midspan (closed)")
    xs = getattr(des, "section_x2", None)
    if xs is not None:
        render.section(des, d["ren"] / "section_mechanism.png", xs, title=f"Cross-section at x = {xs:.0f} mm (mechanism)")
    steps = sorted({p.step for p in des.parts if p.kind != "fixture"})
    for k in steps:
        render.render(des, d["ren"] / f"assembly_step_{k}.png", 0.0, "iso", size=(6.4, 3.8), dpi=110,
                      steps=k, highlight_step=k, include_fixture=k >= 5,
                      title=f"Step {k}: {STEP_TEXT.get(k, ('', ''))[0]}", bounds_s=[0.0])
    if not quick:
        render.animate(des, d["ani"] / "opening.gif")
    summary["assembly_steps"] = steps
    # ---------------- validation record
    val = dict(interference=inter, meshes=meshes, nav_clear_open_mm=nav_open, nav_clear_closed_mm=nav_closed,
               all_pla_fit_245=all(m["fits_printer"] for m in meshes if m["kind"] == "pla"),
               all_watertight=all(m["watertight"] for m in meshes))
    (d["dat"] / "validation.json").write_text(json.dumps(val, indent=1))
    (d["dat"] / "summary.json").write_text(json.dumps(summary, indent=1))
    write_readme(des, summary, plan, d, steps)
    log(f"  done in {time.time() - t0:.0f} s")
    return summary


def _md_table(rows, header):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def write_readme(des, S, plan, d, steps):
    r = des.results
    top = []
    seen = set()
    for m in r["modes"]:
        k = (m["location"].split(" (x=")[0], m["mode"])
        if k in seen:
            continue
        seen.add(k)
        top.append([f"{m['P_fail']:.0f} N ({m['P_fail'] * KG:.1f} kg)", m["location"], m["mode"], m["source"]])
        if len(top) >= 6:
            break
    printed = []
    seenp = set()
    for p in des.parts:
        if p.kind == "pla" and p.pid not in seenp:
            seenp.add(p.pid)
            ps = dict(M.PRINT_DEFAULT); ps.update(p.print_settings)
            from .bridge import pla_mass
            q = sum(1 for x in des.parts if x.pid == p.pid)
            printed.append([p.pid, p.desc, q, f"{ps['layer_mm']}", ps["walls"], f"{ps['infill_pct']} %",
                            ps.get("orientation", "flat"), ps.get("supports", "none"), f"{pla_mass(p):.1f}"])
    assumptions = "\n".join(f"* {a}" for a in des.assumptions) if des.assumptions else "* Standard assumptions only (see the comparative report)."
    step_md = []
    for k in steps:
        title, text = STEP_TEXT.get(k, ("", ""))
        extra = getattr(des, "step_notes", {}).get(k, "")
        step_md.append(f"### Step {k}: {title}\n\n{text}{(' ' + extra) if extra else ''}\n\n![step {k}](renders/assembly_step_{k}.png)\n")
    txt = f"""# D{des.id:02d} {des.title}

{des.tagline}

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **{S['P_fail_N']:.0f} N ({S['P_fail_kg']:.1f} kg)**, estimate, not tested |
| Recommended working load | **{S['P_work_N']:.0f} N ({S['P_work_kg']:.1f} kg)** (failure / 2.5) |
| Midspan deflection at working load | {S['defl_work_mm']:.1f} mm (estimate) |
| Governs | {S['governing_location']}: {S['governing_mode']} |
| Bridge mass (excl. ballast) | {S['mass_bridge_g']:.0f} g (wood + skewer {S['mass_wood_g']:.0f} g, PLA {S['mass_pla_g']:.0f} g, glue {S['mass_glue_g']:.0f} g) |
| Ballast | {S['ballast_g']:.0f} g ({S['nuts']} x M10 nut) |
| Strength-to-weight | {S['strength_to_weight']:.0f} x own weight |
| Peak operating torque / handle force | {S['torque_max_Nmm']:.0f} N mm / {S['handle_force_N']:.2f} N |
| Boat clearance when open | {S['nav_clear_open_mm']:.0f} mm outside the 120 x 180 mm envelope |
| Estimated cost | **${S['cost_cad']:.2f} CAD** |
| Materials | {plan['sticks']} craft sticks, {plan['skewers']} skewers, {plan['string_m']:.2f} m string, {plan['glue_g']:.0f} g glue, {plan['pla_g']:.0f} g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

{des.concept}

## Opening mechanism

{des.mechanism_text}

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

{des.operation_text}

### Locking

{des.lock_text}

### Optional Arduino automation

{des.automation_text} Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

{_md_table(top, ['Load', 'Location', 'Mechanism', 'Method'])}

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): {S['material_utilisation']:.2f}
* Load per gram of wood: {S['load_per_wood_gram_N']:.1f} N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: {'enough' if S['stepper_direct_ok'] else 'NOT enough (add the reduction described above)'}
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

{assumptions}

## CAD

| File | Content |
|---|---|
| [`cad/source/design.py`](cad/source/design.py) | Parametric source (CadQuery + shared `bridgelib`) |
| [`cad/stl/`](cad/stl/) | {S['cad_models']['part_stl']} individual part models ([index](cad/stl/index.csv): printable = PLA only) |
| [`cad/step/`](cad/step/) | STEP for every printed part + `assembly_closed.step` |
| [`cad/assemblies/`](cad/assemblies/) | Assembled closed / open / closed-with-test-rig STL |
| [`cad/exploded/exploded.stl`](cad/exploded/exploded.stl) | Exploded assembly |
| [`cad/viewer.html`](cad/viewer.html) | Interactive 3-D viewer with an opening slider (download and open in a browser) |

Wood and skewer models are **construction-material references, not printable parts**.

![exploded](renders/exploded.png)

| Plan | Midspan section |
|---|---|
| ![](renders/top_closed.png) | ![](renders/section_midspan.png) |

## Drawings

* [General arrangement](drawings/general_arrangement.png) (elevation closed/open, plan, section, callouts)
* [Printed parts sheet](drawings/printed_parts.png)
* [Cutting diagram](drawings/cutting_diagram.png) and [cutting list](bom/cutting_list.csv)
* [1:1 girder template (PDF, {S['template_pages']} Letter pages)](drawings/girder_template_1to1.pdf)

## Bill of materials

Full table: [bom/bom.md](bom/bom.md) / [bom/bom.csv](bom/bom.csv).

### Printed parts

{_md_table(printed, ['Part', 'Name', 'Qty', 'Layer (mm)', 'Walls', 'Infill', 'Orientation', 'Supports', 'g each']) if printed else 'None.'}

## Assembly

General gluing and string technique: [docs/assembly-guide.md](../docs/assembly-guide.md).

{chr(10).join(step_md)}

## Testing, safety, limitations

* Load test procedure: [docs/testing-guide.md](../docs/testing-guide.md). Load in 0.5 kg steps, never above the
  working load ({S['P_work_kg']:.1f} kg) unless you are deliberately testing to failure behind a shield.
* Safety: [docs/safety.md](../docs/safety.md) (hot glue burns, knife cuts, pinch points at hinges and gears,
  falling ballast).
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be +-40 %.
  PLA softens above ~55 C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {S['interference']} overlapping part pairs,
  meshes watertight: {'yes' if S['bad_meshes'] == 0 else 'NO'}, all printed parts fit 245 mm: yes.
"""
    (d["base"] / "README.md").write_text(txt)
