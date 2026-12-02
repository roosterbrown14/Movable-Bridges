"""Common test rig and reusable sub-assemblies.

Test rig (identical for all ten bridges)
----------------------------------------
* Clear gap 250 mm between abutment faces at x = 0 and x = 250.
* Abutment tops at z = -60.  Bridges sit on 60 mm PLA pedestals (or design-
  specific supports) so the bearing level is z = 0.
* Water level z = -150.  Boat navigation envelope: x = 65..185 (120 mm wide
  channel, i.e. a 90 mm beam boat with 15 mm each side), from the water up to
  z = +30 (180 mm air draft above water), any y.  A bridge is "open" when no
  part enters that envelope.
* Deck width 57 mm out-to-out for every design.
* Test load: an 80 x 57 mm rigid loading block centred at midspan.
"""
from __future__ import annotations

import math

import numpy as np

from . import materials as M
from .geometry import (Part, Box, T_translate, T_rot, pla_part, skewer_piece, string_piece)
from .truss import Girder, TrussSpec, deck_and_bracing, Y_C, OUT

GAP = 250.0
ABUT_TOP = -60.0
WATER = -150.0
MID = GAP / 2
BLOCK_L = 80.0
PED_H = 60.0
PED_D = 24.0
PED_W = 70.0


def abutments(design, land_a=200.0, land_b=200.0, width=220.0, pit_a=None, pit_b=None):
    """Test abutments.  pit_a / pit_b = (depth_from_face, half_width): a slot open to
    the floor behind the face (e.g. two blocks with a gap) for bascule tails."""
    h = ABUT_TOP - WATER
    zc = (ABUT_TOP + WATER) / 2
    k = 0
    for name, x0, x1, pit, face in (("A", -land_a, 0.0, pit_a, 0.0), ("B", GAP, GAP + land_b, pit_b, GAP)):
        boxes = []
        if pit is None:
            boxes.append((x0, x1, -width / 2, width / 2))
        else:
            d, hw = pit
            if name == "A":
                boxes += [(x0, -d, -width / 2, width / 2), (-d, 0.0, hw, width / 2), (-d, 0.0, -width / 2, -hw)]
            else:
                boxes += [(GAP + d, x1, -width / 2, width / 2), (GAP, GAP + d, hw, width / 2), (GAP, GAP + d, -width / 2, -hw)]
        for (a, b, ya, yb) in boxes:
            k += 1
            design.add(Part(f"abutment_{name}{k}", f"F{k:02d}", "fixture", Box(b - a, yb - ya, h),
                            T_translate((a + b) / 2, (ya + yb) / 2, zc),
                            desc=f"Test abutment {name} (books / blocks, not part of the bridge)",
                            category="fixture", step=0))


SEAT_Z = -40.0     # bearing level of deck-truss bottom chords (10 - depth)


def pedestal(design, name, x_center, side="A", lip=True, w=PED_W, h=None, d=PED_D, step=5, y=0.0, top=SEAT_Z):
    """Pedestal standing on the abutment with its top (bearing surface) at z=top."""
    h = (top - ABUT_TOP) if h is None else h
    T = T_translate(x_center, y, top)
    if side == "B":
        T = T @ T_rot("z", 180)
    p = pla_part(name, "", "pedestal", T, desc="Bearing pedestal (seat)", w=w, d=d, h=h, lip=lip)
    p.category, p.step = "support", step
    return design.add(p)


def leaf_trusses(design, prefix, spec: TrussSpec, group, step=1, label="", seat_bottom=(), bracing="under"):
    gL = Girder(f"{prefix}L", spec, -1, group).build(design.model, design.parts, step, f"{label} girder -y")
    gR = Girder(f"{prefix}R", spec, +1, group).build(design.model, design.parts, step, f"{label} girder +y")
    deck_and_bracing(design.model, design.parts, gL, gR, group, step=step + 1, label=label, seat_bottom=seat_bottom, bracing=bracing)
    return gL, gR


def line_load(design, girders, xa=MID - BLOCK_L / 2, xb=MID + BLOCK_L / 2):
    """Spread a unit load uniformly over x in [xa, xb] on the top chords of the given
    girders and lump it to top nodes (lever rule)."""
    out = {}
    for g in girders:
        xs = g.top_x
        for i in range(len(xs) - 1):
            a, b = max(xa, xs[i]), min(xb, xs[i + 1])
            if b <= a:
                continue
            L = xs[i + 1] - xs[i]
            w = (b - a)
            xc = (a + b) / 2
            fi = w * (xs[i + 1] - xc) / L
            fj = w * (xc - xs[i]) / L
            out[g.top_names[i]] = out.get(g.top_names[i], 0) + fi
            out[g.top_names[i + 1]] = out.get(g.top_names[i + 1], 0) + fj
        # loads outside the node range go to the end node
        if xa < xs[0]:
            out[g.top_names[0]] = out.get(g.top_names[0], 0) + (min(xb, xs[0]) - xa)
        if xb > xs[-1]:
            out[g.top_names[-1]] = out.get(g.top_names[-1], 0) + (xb - max(xa, xs[-1]))
    design.load_nodes = list(out.items())


def plank_check(design, span=2 * Y_C, plies=1, label="deck planks under the loading block"):
    """Deck planks under the loading block: each plank simply supported between
    girder centre lines with the block load spread uniformly across its span."""
    n = BLOCK_L / M.STICK_W
    S = M.STICK_W * (plies * M.STICK_T) ** 2 / 6
    M_per_P = (1.0 / n) * span / 8.0
    P_cap = M.WOOD.fb * S / M_per_P
    design.local_checks.append(dict(name="deck_planks", loc=label, member="deck plank",
                                    mode="plank bending across the girders", P_cap=P_cap,
                                    source="hand calculation (simply supported plank)"))
    return P_cap


def pin_capacity(t_boss=9.0, t_block=8.0, shear_planes=1):
    """Capacity (N) of a 3 mm skewer pin through printed bores."""
    shear = shear_planes * M.BAMBOO.fv * M.SKEWER_A
    bearing = M.PLA_BEARING * M.SKEWER_D * min(t_boss, t_block)
    return min(shear, bearing), ("skewer pin shear" if shear < bearing else "PLA bore bearing")


def winch(design, prefix, x, y, z_base, group="fixed", step=4, drum_d=16.0, crank_r=30.0, rot_z=0.0, h_axis=22.0):
    """Ratchet winch: frame + drum/ratchet + pawl + skewer axle + crank (outside the
    -y cheek).  Frame base at z_base, drum axis along Y (before rot_z)."""
    from .geometry import apply
    gap, cheek = 30.0, 4.0
    T0 = T_translate(x, y, z_base) @ T_rot("z", rot_z)
    fr = design.add(pla_part(f"{prefix}_frame", "", "winch_frame", T0, desc="Winch frame", gap=gap, h_axis=h_axis))
    dr = design.add(pla_part(f"{prefix}_drum", "", "winch_drum", T0 @ T_translate(0, 0, h_axis),
                             desc="Winch drum with ratchet wheel", drum_d=drum_d))
    pw = design.add(pla_part(f"{prefix}_pawl", "", "pawl", T0 @ T_translate(19.0, -13.0, h_axis + 8.0) @ T_rot("y", -154),
                             desc="Ratchet pawl", L=11.0))
    cr = design.add(pla_part(f"{prefix}_crank", "", "crank", T0 @ T_translate(0, -(gap / 2 + cheek + 0.5), h_axis) @ T_rot("z", 180),
                             desc="Crank 30 mm", r=crank_r))
    c = apply(T0, [(0, -(gap / 2 + cheek + 14.0), h_axis), (0, gap / 2 + cheek + 3.0, h_axis)])
    design.add(skewer_piece(f"{prefix}_axle", "", c[0], c[1], desc="Winch axle (skewer)",
                            category="mechanism", group=group, step=step))
    c2 = apply(T0, [(19.0, -(gap / 2 + cheek + 2.0), h_axis + 8.0), (19.0, -gap / 2 + 4.5, h_axis + 8.0)])
    design.add(skewer_piece(f"{prefix}_pawlpin", "", c2[0], c2[1], desc="Pawl pivot pin",
                            category="mechanism", group=group, step=step))
    for p in (fr, dr, pw, cr):
        p.category, p.step, p.group = "mechanism", step, group
    return dict(drum_axis=apply(T0, [(0, 0, h_axis)])[0], drum_r=drum_d / 2, frame=fr, drum=dr)


def cw_ballast(design, name, T, n_nuts, group, step=5, lx=30.0, ly=24.0, lz=20.0):
    """Counterweight box with n M10 nuts (nuts shown as a single steel block)."""
    box = design.add(pla_part(name, "", "cw_box", T, desc=f"Counterweight box ({n_nuts} x M10 nuts)",
                              lx=lx, ly=ly, lz=lz))
    box.category, box.step, box.group = "counterweight", step, group
    # nuts: represent the steel as a block with the right mass
    if n_nuts > 0:
        vol = n_nuts * M.NUT_M10_G / M.STEEL.density * 1000  # mm^3
        inner = (lx - 3.2) * (ly - 3.2)
        h = min(vol / inner, lz - 2.0)
        sx = lx - 3.4
        sy = ly - 3.4
        if vol / inner > lz - 2:
            sx = sy = math.sqrt(vol / h)
        st = Part(f"{name}_nuts", "H01", "steel", Box(sx, sy, h), T @ T_translate(0, 0, 1.6 + h / 2 + 0.05),
                  desc="M10 hex nuts (ballast)", category="counterweight", group=group, step=step)
        # density correction so the block has exactly n_nuts * 10.6 g
        st.color = None
        design.add(st)
    design.ballast_nuts += n_nuts
    return box


def bolt_lock(design, name, x_leaf, x_fixed, y, z_bore, leaf_group, base_z, step=6, leaf_base_z=None):
    """Sliding skewer bolt: one guide on the moving leaf, one on the fixed support.
    Returns the parts.  The bolt (skewer) is drawn engaged (closed state)."""
    from .geometry import pla_part, skewer_piece
    h_fixed = z_bore - base_z + 5.0
    gf = design.add(pla_part(f"{name}_fixed", "", "bolt_guide", T_translate(x_fixed, y, base_z),
                             desc="Lock bolt guide (fixed)", L=10.0, w=10.0, h=h_fixed))
    gf.category, gf.step = "lock", step
    lb = z_bore - 5.0 if leaf_base_z is None else leaf_base_z
    gl = design.add(pla_part(f"{name}_leaf", "", "bolt_guide", T_translate(x_leaf, y, lb),
                             desc="Lock bolt guide (on leaf)", L=10.0, w=10.0, h=z_bore - lb + 5.0))
    gl.category, gl.step, gl.group, gl.glue_area = "lock", step, leaf_group, 100.0
    xa, xb = sorted([x_leaf, x_fixed])
    bolt = design.add(skewer_piece(f"{name}_bolt", "", (xa - 4, y, z_bore), (xb + 12, y, z_bore),
                                   desc="Lock bolt (skewer)", category="lock", step=step))
    return gf, gl, bolt


def tower(design, name, x, y, z_base, height, step=5, group="fixed", cap=True):
    """Four-skewer lattice tower (20 x 20 mm) with printed base and cap.
    Faces are braced with craft-stick zig-zags.  Returns the cap top z and axle z."""
    from .geometry import pla_part, skewer_piece, stick_piece
    inset = 3.5
    base_h, cap_h = 10.0, 12.0
    b = design.add(pla_part(f"{name}_base", "", "tower_base", T_translate(x, y, z_base), desc="Tower base"))
    b.category, b.step, b.group = "support", step, group
    z0 = z_base + 3.0
    z1 = z_base + height - cap_h + 8.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = x + sx * (10 - inset), y + sy * (10 - inset)
            design.add(skewer_piece(f"{name}_leg{sx}{sy}", "", (px, py, z0), (px, py, z1), desc="Tower leg (skewer)",
                                    category="tower", group=group, step=step))
    # zig-zag face bracing on the two faces normal to y (sticks flat on the face)
    import math as _m
    span_z = (z1 - 8.0) - (z_base + base_h)
    n = max(1, int(_m.ceil(span_z / 95.0)))
    dz = span_z / n
    for fy in (-1, 1):
        for k in range(n):
            za = z_base + base_h + k * dz
            zb_ = za + dz
            ang = _m.degrees(_m.atan2(dz, 13.0))
            L = _m.hypot(dz, 13.0)
            xs = (x - 6.5, x + 6.5) if k % 2 == 0 else (x + 6.5, x - 6.5)
            cx, cz = (xs[0] + xs[1]) / 2, (za + zb_) / 2
            from .geometry import T_rot as _R
            p = stick_piece(f"{name}_br{fy}{k}", "", (cx, y + fy * 11.0, cz), min(L - 4.0, M.STICK_USABLE), axis="x", on_edge=False,
                            desc="Tower face brace", category="tower", group=group, step=step, glue_area=60.0)
            p.T = T_translate(cx, y + fy * 11.0, cz) @ _R("y", -ang if xs[0] < xs[1] else ang)
            p.spec = Box(min(L - 4.0, M.STICK_USABLE), M.STICK_T, M.STICK_W)
            design.add(p)
    ztop = z_base + height
    if cap:
        c = design.add(pla_part(f"{name}_cap", "", "tower_cap", T_translate(x, y, ztop - cap_h), desc="Tower cap with axle bore"))
        c.category, c.step, c.group = "support", step, group
    return ztop, ztop - cap_h + 6.0 + 3.0


def trunnions(design, gL, gR, node_idx, xt, zt, group, hub_boss=(True, True), tower_base_l=22.0, label=""):
    """Stub trunnions on both girders at top node `node_idx`: hub plates, skewer stub
    axles, printed bearing towers, and the matching analysis nodes/links/supports.
    Returns the names of the two trunnion nodes."""
    import numpy as _np
    from .geometry import pla_part as _pp, skewer_piece as _sk
    m = design.model
    cap, mode = pin_capacity(t_boss=9.0, t_block=8.0)
    names = []
    for side, g in ((-1, gL), (1, gR)):
        T = T_translate(xt, side * OUT, zt) @ (T_rot("z", 180) if side < 0 else _np.eye(4))
        boss = hub_boss[0 if side < 0 else 1]
        h = design.add(_pp(f"{group}_hub{side:+d}", "", "hub_plate", T, desc="Trunnion hub plate",
                           L=34.0, H=40.0, t=3.0, boss_d=11.0, boss_l=6.0 if boss else 0.0))
        h.category, h.group, h.step, h.glue_area = "mechanism", group, 3, 300.0
        design.add(_sk(f"{group}_stub{side:+d}", "", (xt, side * (OUT + 1.0), zt), (xt, side * 49.0, zt),
                       desc="Trunnion stub axle", category="mechanism", group=group, step=3))
        tw = design.add(_pp(f"{group}_tower{side:+d}", "", "bearing_block", T_translate(xt, side * 42.0, ABUT_TOP),
                            desc="Trunnion bearing tower", h_axis=zt - ABUT_TOP, w=10.0, t=8.0, base_l=tower_base_l))
        tw.category, tw.step = "support", 5
        tn = m.node(f"TRN{group}{side:+d}", (xt, side * Y_C, zt))
        names.append(tn)
        hub_cap = M.GLUE.fv * 300.0
        i_b = [k for k, x in enumerate(g.bot_x) if abs(x - xt) < g.pitch * 0.75]
        for nd in [g.top_names[node_idx]] + [g.bot_names[k] for k in i_b]:
            m.truss(f"HUB{group}{side:+d}{nd}", tn, nd, M.PLA.E * 60.0, member="hub plate",
                    loc=f"{label} trunnion hub plate ({'+y' if side > 0 else '-y'})", cap_t=hub_cap, cap_c=hub_cap,
                    mode_t="hub plate glue shear", mode_c="hub plate glue shear", group=group)
        m.support(f"TRz{group}{side:+d}", tn, (0, 0, 1), member="trunnion",
                  loc=f"{label} trunnion stub ({'+y' if side > 0 else '-y'})", cap_t=cap, cap_c=cap, mode_t=mode, mode_c=mode)
        m.support(f"TRx{group}{side:+d}", tn, (1, 0, 0), member="trunnion", loc=f"{label} trunnion stub (horizontal)",
                  cap_t=cap, cap_c=cap, mode_t=mode, mode_c=mode)
    m.truss(f"HUBy+{group}", names[1], gL.top_names[node_idx], M.PLA.E * 20.0, member="hub (out-of-plane)", nocheck=True, group=group)
    m.truss(f"HUBy-{group}", names[0], gR.top_names[node_idx], M.PLA.E * 20.0, member="hub (out-of-plane)", nocheck=True, group=group)
    m.support(f"TRy{group}", names[1], (0, 1, 0), member="trunnion", nocheck=True)
    return names
