"""Bill of materials, cutting lists, stock packing and cost."""
from __future__ import annotations

import csv
import math
from collections import OrderedDict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import materials as M
from .bridge import pla_mass
from .charts import SERIES, TEXT, TEXT2, style

COLUMNS = ["Part ID", "Component", "Description", "Dimensions (mm)", "Material", "Qty",
           "Unit cost (CAD)", "Total cost (CAD)", "Supplier", "Product link", "Manufacturing / purchasing notes"]


def _dims(p):
    e = np.sort(p.local_mesh.extents)[::-1]
    return " x ".join(f"{v:.1f}" for v in e)


def pack(lengths, stock, kerf=M.KERF):
    """First-fit decreasing.  lengths: list of (length, label).  Returns list of bins
    (each a list of (length, label))."""
    bins = []
    for L, lab in sorted(lengths, key=lambda t: -t[0]):
        if L > stock + 1e-6:
            raise ValueError(f"piece {lab} {L:.1f} mm longer than stock {stock}")
        for b in bins:
            used = sum(x for x, _ in b) + kerf * len(b)
            if used + L <= stock + 1e-6:
                b.append((L, lab))
                break
        else:
            bins.append([(L, lab)])
    return bins


def material_plan(design):
    """Stock usage: craft sticks (square-cut pieces from the 104 mm usable length;
    deck planks are half sticks that keep the rounded end), skewers, string."""
    sq, half, sk = [], 0, []
    for p in design.parts:
        if p.kind == "wood":
            if p.category == "deck" and abs(p.cut_len - 57.0) < 1.0:
                half += 1
            else:
                sq.append((p.cut_len, p.pid))
        elif p.kind == "skewer":
            sk.append((p.cut_len, p.pid))
    stick_bins = pack(sq, M.STICK_USABLE)
    sticks = len(stick_bins) + math.ceil(half / 2)
    skewer_bins = pack(sk, M.SKEWER_USABLE) if sk else []
    string_mm = sum(p.cut_len for p in design.parts if p.kind == "string")
    glue_g = design.glue_mass()
    pla_g = sum(pla_mass(p) for p in design.parts if p.kind == "pla")
    return dict(stick_bins=stick_bins, half_planks=half, sticks=sticks,
                skewer_bins=skewer_bins, skewers=len(skewer_bins),
                string_m=string_mm / 1000.0, glue_g=glue_g, glue_sticks=M.glue_sticks_for(glue_g),
                pla_g=pla_g * 1.05, nuts=design.ballast_nuts)


def bom_rows(design):
    plan = material_plan(design)
    P = M.PRICES
    purchased = [
        ["B01", "Craft sticks", "Birch popsicle sticks, 114 x 10 x 2 mm (incl. 10 % spare)", "114 x 10 x 2", "Birch",
         math.ceil(plan["sticks"] * 1.1), P["stick"][1], None, P["stick"][3], "", P["stick"][2]],
        ["B02", "Bamboo skewers", "3 mm x 300 mm (incl. spare)", "300 x 3 dia", "Bamboo",
         max(1, math.ceil(plan["skewers"] * 1.1 + 1)), P["skewer"][1], None, P["skewer"][3], "", P["skewer"][2]],
        ["B03", "String", "#18 braided nylon mason line (m, incl. 20 % for knots)", "1.2 dia", "Nylon",
         round(plan["string_m"] * 1.2 + 0.2, 1), P["string"][1], None, P["string"][3], "", P["string"][2]],
        ["B04", "Hot-glue sticks", f"Mini 7 x 100 mm low-temp sticks (est. {plan['glue_g']:.0f} g glue + 30 % waste)",
         "100 x 7 dia", "EVA", math.ceil(plan["glue_sticks"] * 1.3 + 0.5), P["glue"][1], None, P["glue"][3], "", P["glue"][2]],
        ["B05", "PLA filament", f"1.75 mm PLA for all printed parts (g, incl. 5 % purge/brim)", "-", "PLA",
         round(plan["pla_g"], 0), P["pla"][1], None, P["pla"][3], "", P["pla"][2]],
    ]
    if plan["nuts"]:
        purchased.append(["B06", "Ballast nuts", "M10 zinc hex nuts, 10.6 g each (counterweight)", "M10", "Steel",
                          plan["nuts"], P["nut_m10"][1], None, P["nut_m10"][3], "", P["nut_m10"][2]])
    purchased.append(["B07", "Grease", "Petroleum jelly on printed pivots / slides (smear)", "-", "-", 1, 0.0, None,
                      P["grease"][3], "", "Shop stock; no cost counted"])
    for r in purchased:
        r[7] = round(r[5] * r[6], 2)
        r[6] = round(r[6], 3)
    # manufactured
    groups = OrderedDict()
    for p in design.parts:
        if p.kind in ("fixture",):
            continue
        groups.setdefault(p.pid, []).append(p)
    made = []
    for pid, plist in groups.items():
        p = plist[0]
        q = len(plist)
        if p.kind == "wood":
            mat = "Birch craft stick (wood - NOT printed)"
            note = f"Cut to {p.cut_len:.1f} mm" + (" (angled ends: mark from 1:1 template)" if p.category == "web" else "")
            if p.category == "deck":
                note = "Half stick: cut a craft stick in the middle"
            dims = _dims(p)
        elif p.kind == "skewer":
            mat = "Bamboo skewer (NOT printed)"
            note = f"Cut to {p.cut_len:.0f} mm"
            dims = f"{p.cut_len:.0f} x 3 dia"
        elif p.kind == "string":
            mat = "Nylon string"
            L = sum(x.cut_len for x in plist)
            q = 1
            note = f"Total {L / 1000:.2f} m incl. 40 mm per knot; tie with a clove hitch + glue dab"
            dims = f"{L:.0f} long (total)"
        elif p.kind == "pla":
            g = pla_mass(p)
            ps = dict(M.PRINT_DEFAULT)
            ps.update(p.print_settings)
            mat = "PLA (3D printed)"
            note = (f"{ps['layer_mm']} mm layers, {ps['walls']} walls, {ps['infill_pct']} % infill, "
                    f"{ps.get('orientation', 'flat')}, supports: {ps.get('supports', 'none')}; ~{g:.1f} g each, "
                    f"~{g / 11 * 60 + 6:.0f} min each")
            dims = _dims(p)
        elif p.kind == "steel":
            mat = "Steel"
            note = "Purchased (see B06)"
            dims = "M10"
            q = design.ballast_nuts
        else:
            continue
        made.append([pid, p.desc or p.category, f"{p.category}", dims, mat, q, "", "", "Made in shop", "", note])
    return purchased, made, plan


def write_bom(design, out_dir):
    purchased, made, plan = bom_rows(design)
    total = sum(r[7] for r in purchased)
    with open(out_dir / "bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Section"] + COLUMNS)
        for r in purchased:
            w.writerow(["Purchased"] + r)
        for r in made:
            w.writerow(["Manufactured"] + r)
        w.writerow(["Total", "", "", "", "", "", "", "", round(total, 2), "", "", ""])
    md = [f"# D{design.id:02d} {design.title} - bill of materials\n",
          "Prices are Canadian retail **estimates** (late 2026), not quotes. Product links are left blank "
          "because no specific listing was verified; buy any equivalent item.\n",
          "## Purchased materials\n", "| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    for r in purchased:
        md.append("| " + " | ".join(str(x) for x in r) + " |")
    md.append(f"| | **Total** | | | | | | **${total:.2f}** | | | |\n")
    md += ["## Manufactured parts\n",
           "Wood pieces are **construction materials cut by hand, not printed**. Only rows marked PLA are 3-D printed.\n",
           "| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    for r in made:
        md.append("| " + " | ".join(str(x) for x in r) + " |")
    md += ["\n## Material quantities\n",
           f"* Craft sticks: **{plan['sticks']}** ({len(plan['stick_bins'])} for square-cut pieces + "
           f"{math.ceil(plan['half_planks'] / 2)} cut in half for {plan['half_planks']} deck planks)",
           f"* Skewers: **{plan['skewers']}**",
           f"* String: **{plan['string_m']:.2f} m** (incl. knot allowance)",
           f"* Hot glue: **{plan['glue_g']:.1f} g** (~{plan['glue_sticks']:.1f} mini sticks before waste)",
           f"* PLA: **{plan['pla_g']:.0f} g**",
           f"* M10 ballast nuts: **{plan['nuts']}**" if plan["nuts"] else "* Additional hardware: none (no metal hardware needed)",
           ]
    (out_dir / "bom.md").write_text("\n".join(md) + "\n")
    # cutting list csv
    with open(out_dir / "cutting_list.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["stock", "stock_no", "pieces (part id:length mm)", "offcut_mm"])
        for k, b in enumerate(plan["stick_bins"], 1):
            used = sum(x for x, _ in b) + M.KERF * (len(b) - 1)
            w.writerow(["craft stick (104 usable)", k, "; ".join(f"{lab}:{L:.1f}" for L, lab in b), round(M.STICK_USABLE - used, 1)])
        for k, b in enumerate(plan["skewer_bins"], 1):
            used = sum(x for x, _ in b) + M.KERF * (len(b) - 1)
            w.writerow(["skewer (284 usable)", k, "; ".join(f"{lab}:{L:.0f}" for L, lab in b), round(M.SKEWER_USABLE - used, 1)])
        if plan["half_planks"]:
            w.writerow(["craft stick (cut in half)", "-", f"deck plank x {plan['half_planks']}", 0])
    return dict(total_cost=total, plan=plan)


def cutting_diagram(design, path):
    plan = material_plan(design)
    patterns = OrderedDict()
    for b in plan["stick_bins"]:
        key = tuple((round(L, 1), lab) for L, lab in b)
        patterns[key] = patterns.get(key, 0) + 1
    sk = OrderedDict()
    for b in plan["skewer_bins"]:
        key = tuple((round(L, 0), lab) for L, lab in b)
        sk[key] = sk.get(key, 0) + 1
    rows = list(patterns.items())
    rows_sk = list(sk.items())
    n = len(rows) + len(rows_sk) + (1 if plan["half_planks"] else 0)
    fig, ax = plt.subplots(figsize=(9, 0.36 * n + 1.6), dpi=130)
    pids = sorted({lab for b in plan["stick_bins"] + plan["skewer_bins"] for _, lab in b})
    cmap = {p: SERIES[i % len(SERIES)] for i, p in enumerate(pids)}
    y = 0
    labels = []

    def bar(pattern, stock, usable, count, kind):
        nonlocal y
        ax.add_patch(plt.Rectangle((0, y - 0.32), stock, 0.64, fc="#f3ece0", ec="#b9a888", lw=0.6))
        x = (stock - usable) / 2
        for L, lab in pattern:
            ax.add_patch(plt.Rectangle((x, y - 0.26), L, 0.52, fc=cmap[lab], ec="white", lw=1.0, alpha=0.9))
            if L > 14:
                ax.text(x + L / 2, y, f"{lab} {L:.0f}", ha="center", va="center", fontsize=6.5, color="white", weight="bold")
            x += L + M.KERF
        labels.append(f"{kind} x {count}")
        y += 1

    for pat, c in rows:
        bar(pat, M.STICK_L, M.STICK_USABLE, c, "stick")
    if plan["half_planks"]:
        ax.add_patch(plt.Rectangle((0, y - 0.32), M.STICK_L, 0.64, fc="#f3ece0", ec="#b9a888", lw=0.6))
        ax.plot([57, 57], [y - 0.32, y + 0.32], color=TEXT, lw=1)
        ax.text(28, y, "deck plank 57", ha="center", va="center", fontsize=6.5, color=TEXT)
        ax.text(85, y, "deck plank 57", ha="center", va="center", fontsize=6.5, color=TEXT)
        labels.append(f"stick x {math.ceil(plan['half_planks'] / 2)}")
        y += 1
    for pat, c in rows_sk:
        bar(pat, M.SKEWER_L, M.SKEWER_USABLE, c, "skewer")
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=7.5, color=TEXT)
    ax.set_ylim(len(labels) - 0.5, -0.8)
    ax.set_xlim(-2, max(M.SKEWER_L if rows_sk else M.STICK_L, M.STICK_L) + 2)
    ax.set_xlabel("mm along the stock (sticks: 5 mm rounded ends discarded; skewers: 8 mm tip/butt discarded; 1 mm kerf)")
    style(ax, f"D{design.id:02d}: cutting diagram",
          f"{plan['sticks']} craft sticks, {plan['skewers']} skewers. Labels = part id + length (mm).")
    ax.grid(False)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
