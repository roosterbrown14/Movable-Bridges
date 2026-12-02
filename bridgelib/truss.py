"""Popsicle-stick deck-truss girders: CAD pieces + analysis members together.

Standard cross-section (all truss bridges, D01-D08)
---------------------------------------------------
* Two Warren girders at y = +-24.5 mm (chord centre lines), 57 mm out-to-out.
* Chords: 2 plies of 10 x 2 mm sticks on edge, glued face to face, butt joints
  staggered by half a stick.  Chord section 4 x 10 mm.
* Webs: single sticks glued on the chord faces.  Consecutive webs alternate
  between the outer and inner face so no two webs on one face share a node.
* Deck: 57 mm planks (half sticks) laid flat across the top chords at 10 mm
  pitch.  The deck braces the top (compression) chord continuously.
* Bottom bracing: skewer struts under every bottom node + nylon string X.
* Sway bracing: nylon string V-frames between top and bottom nodes.

Local frame: x along the girder, z up.  Top chord occupies z = 0..10, deck
planks z = 10..12, bottom chord z = 10-D .. 20-D.  Node points sit on chord
centre lines (z = 5 and z = 15-D).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import materials as M
from .geometry import Part, stick_piece, skewer_piece, string_piece, web_prism, T_translate

Y_C = 24.5                       # girder centre line
OUT = 28.5                       # out-to-out half width
DECK_W = 57.0
CHORD_H = M.STICK_W              # 10
PLY = M.STICK_T                  # 2


@dataclass
class TrussSpec:
    x0: float
    x1: float
    n_panels: int
    depth: float = 50.0          # top of top chord to bottom of bottom chord
    posts: str = "none"          # none | left | right | both  (end posts -> bottom nodes under T0/Tn)
    top_ext: tuple = (6.0, 6.0)  # top chord overhang beyond end nodes (left, right)
    deck: bool = True
    deck_range: tuple | None = None  # x-range of deck planks (default chord extent)
    sway_every: int = 2          # sway V-frame at every n-th bottom node (and ends)
    post_dx: tuple = (0.0, 0.0)  # shift of the end-post bottom nodes (lets hinged segments meet)


def euler(E, I, L, K=1.0):
    return math.pi ** 2 * E * I / (K * L) ** 2


def _ply_pieces(xa, xb, offset):
    """Split a chord ply from xa to xb into stick pieces <= usable length,
    first piece shortened by `offset` for staggering."""
    out = []
    x = xa
    first = True
    U = M.STICK_USABLE
    while x < xb - 1e-6:
        L = U - offset if (first and offset > 0) else U
        L = min(L, xb - x)
        out.append((x, x + L))
        x += L
        first = False
    # avoid a tiny last piece: merge by rebalancing the last two
    if len(out) >= 2 and (out[-1][1] - out[-1][0]) < 25:
        a0, _ = out[-2]
        b1 = out[-1][1]
        mid = (a0 + b1) / 2
        out[-2] = (a0, mid)
        out[-1] = (mid, b1)
    return out


class Girder:
    """One Warren girder.  Call build() to create nodes/elements in `model`
    and Parts in `parts`."""

    def __init__(self, prefix, spec: TrussSpec, side: int, group: str, xform=None):
        self.p = prefix
        self.s = spec
        self.side = side              # +1 for the +y girder, -1 for the -y girder
        self.group = group
        self.y = side * Y_C
        n = spec.n_panels
        self.pitch = (spec.x1 - spec.x0) / n
        self.zt = 5.0
        self.zb = 15.0 - spec.depth
        self.top_x = [spec.x0 + i * self.pitch for i in range(n + 1)]
        self.bot_x = [spec.x0 + (i + 0.5) * self.pitch for i in range(n)]
        if spec.posts in ("left", "both"):
            self.bot_x = [spec.x0 + spec.post_dx[0]] + self.bot_x
        if spec.posts in ("right", "both"):
            self.bot_x = self.bot_x + [spec.x1 + spec.post_dx[1]]
        self.top_names = [f"{prefix}T{i}" for i in range(len(self.top_x))]
        self.bot_names = [f"{prefix}B{i}" for i in range(len(self.bot_x))]

    # ------------------------------------------------------------------
    def web_path(self):
        """Sequence of nodes along the web zig-zag."""
        s = self.s
        seq = []
        bi = 0
        if s.posts in ("left", "both"):
            seq.append(("B", 0))
            bi = 1
        n = s.n_panels
        for i in range(n):
            seq.append(("T", i))
            seq.append(("B", bi))
            bi += 1
        seq.append(("T", n))
        if s.posts in ("right", "both"):
            seq.append(("B", bi))
        return seq

    def xz(self, node):
        kind, i = node
        return (self.top_x[i], self.zt) if kind == "T" else (self.bot_x[i], self.zb)

    def name(self, node):
        kind, i = node
        return self.top_names[i] if kind == "T" else self.bot_names[i]

    # ------------------------------------------------------------------
    def build(self, model, parts, step=1, label="", top_braced=True):
        s, y, g = self.s, self.y, self.group
        lab = label or self.p
        for nm, x in zip(self.top_names, self.top_x):
            model.node(nm, (x, y, self.zt))
        for nm, x in zip(self.bot_names, self.bot_x):
            model.node(nm, (x, y, self.zb))

        E = M.WOOD.E
        A_ch = 2 * M.STICK_A
        # ---- chord capacities
        p = self.pitch
        I_in = 2 * M.STICK_T * CHORD_H ** 3 / 12          # in-plane, strong (333)
        I_out = CHORD_H * (2 * PLY) ** 3 / 12               # out-of-plane (53.3)
        crush = M.WOOD.fc * A_ch
        cap_t_chord = min(M.WOOD.ft * M.STICK_A,             # one ply carries all at a butt joint
                          2 * M.GLUE.fv * (M.STICK_USABLE / 2) * CHORD_H)
        top_c = min(crush, euler(E, I_in, p)) if top_braced else min(crush, euler(E, I_in, p), euler(E, I_out, p))
        bot_spacing = np.diff(self.bot_x).max() if len(self.bot_x) > 1 else p
        bot_c = min(crush, euler(E, I_in, bot_spacing), euler(E, I_out, bot_spacing))
        chord_EA = 0.9 * E * A_ch                           # 10 % allowance for splice slip

        for i in range(len(self.top_names) - 1):
            model.truss(f"{self.p}TC{i}", self.top_names[i], self.top_names[i + 1], chord_EA,
                        member="top chord", loc=f"{lab} top chord panel {i + 1}",
                        cap_t=cap_t_chord, cap_c=top_c,
                        mode_t="chord ply tension at a butt splice",
                        mode_c="top chord crushing / in-plane buckling" if top_braced else "top chord buckling",
                        group=g)
        for i in range(len(self.bot_names) - 1):
            model.truss(f"{self.p}BC{i}", self.bot_names[i], self.bot_names[i + 1], chord_EA,
                        member="bottom chord", loc=f"{lab} bottom chord panel {i + 1}",
                        cap_t=cap_t_chord, cap_c=bot_c,
                        mode_t="chord ply tension at a butt splice",
                        mode_c="bottom chord lateral buckling between brace points", group=g)

        # ---- chord CAD (two plies each, staggered)
        tx0 = self.top_x[0] - s.top_ext[0]
        tx1 = self.top_x[-1] + s.top_ext[1]
        bx0 = self.bot_x[0] - (s.top_ext[0] if s.posts in ("left", "both") else 6.0)
        bx1 = self.bot_x[-1] + (s.top_ext[1] if s.posts in ("right", "both") else 6.0)
        for chord, (xa, xb), zc in (("TC", (tx0, tx1), 5.0), ("BC", (bx0, bx1), self.zb)):
            for ply, off in ((0, 0.0), (1, M.STICK_USABLE / 2)):
                yc = y + self.side * (-1 + 2 * ply) * 1.0 * -1    # ply 0 inner, ply 1 outer
                yc = y - self.side * 1.0 if ply == 0 else y + self.side * 1.0
                for k, (a, b) in enumerate(_ply_pieces(xa, xb, off)):
                    L = b - a
                    parts.append(stick_piece(f"{self.p}{chord}_p{ply}_{k}", "", ((a + b) / 2, yc, zc), L,
                                             axis="x", on_edge=True, category="chord", group=g, step=step,
                                             desc=f"{'Top' if chord == 'TC' else 'Bottom'} chord ply",
                                             glue_area=L * CHORD_H * 0.5))

        # ---- webs
        path = self.web_path()
        z_lo, z_hi = self.zb - CHORD_H / 2, self.zt + CHORD_H / 2
        for k in range(len(path) - 1):
            a, b = path[k], path[k + 1]
            (xa, za), (xb, zb) = self.xz(a), self.xz(b)
            L = math.hypot(xb - xa, zb - za)
            sin_t = abs(zb - za) / L
            A_ov = CHORD_H * CHORD_H / max(sin_t, 0.2)       # parallelogram lap area per end
            k_joint = M.GLUE_G * A_ov / M.GLUE_FILM
            EA = 1.0 / (L / (E * M.STICK_A) + 2.0 / k_joint)
            L_clear = max(L - CHORD_H / max(sin_t, 0.2), 10.0)
            cap_c = min(euler(E, M.STICK_I_WEAK, L_clear), M.WOOD.fc * M.STICK_A,
                        M.GLUE.fv * A_ov * 3.0)               # glue rarely governs in compression (bearing)
            cap_t = min(M.WOOD.ft * M.STICK_A, M.GLUE.fv * A_ov)
            is_post = abs(xb - xa) < 1e-6
            kind = "post" if is_post else "diagonal"
            model.truss(f"{self.p}W{k}", self.name(a), self.name(b), EA,
                        member=kind, loc=f"{lab} {kind} {k + 1} (x={0.5 * (xa + xb):.0f})",
                        cap_t=cap_t, cap_c=cap_c,
                        mode_t="hot-glue lap joint shear at web end",
                        mode_c="web stick buckling (weak axis)", group=g,
                        glue_area=A_ov)
            face = 1 if k % 2 == 0 else -1                    # +1 outer, -1 inner
            yw = y + self.side * face * (2.0 + 1.0)
            spec, cut = web_prism((xa, za), (xb, zb), z_lo, z_hi, x_lo=tx0, x_hi=tx1)
            dx = 0.0
            if is_post:              # end posts sit just inside the end of the girder
                dx = (CHORD_H / 2 - 0.5) * (1 if abs(xa - self.top_x[0]) < 1e-6 or abs(xa - self.bot_x[0]) < 1e-6 else -1)
            parts.append(Part(f"{self.p}W{k}", "", "wood", spec, T_translate(dx, yw, 0),
                              desc=f"Web {kind} ({'outer' if face > 0 else 'inner'} face)",
                              category="web", group=g, step=step, cut_len=cut,
                              glue_area=2 * A_ov))
        return self


def deck_and_bracing(model, parts, gL: Girder, gR: Girder, group, step=2, label="", seat_bottom=(), bracing="under"):
    """Deck planks + diaphragm members on top, skewer struts + string X on the
    bottom, string V sway frames.  gL is the -y girder, gR the +y girder."""
    s = gL.s
    E = M.WOOD.E
    # ---- deck planks (CAD) and diaphragm (analysis)
    if s.deck:
        xa, xb = s.deck_range or (gL.top_x[0] - s.top_ext[0], gL.top_x[-1] + s.top_ext[1])
        n = int(math.floor((xb - xa) / M.STICK_W + 1e-6))
        x = xa + (xb - xa - n * M.STICK_W) / 2 + M.STICK_W / 2
        for k in range(n):
            parts.append(stick_piece(f"{gL.p}{gR.p}DK{k}", "", (x + k * M.STICK_W, 0, 10 + M.STICK_T / 2),
                                     DECK_W, axis="y", on_edge=False, category="deck", group=group, step=step,
                                     desc="Deck plank (half stick)", glue_area=2 * M.STICK_W * 4))
    for i, (a, b) in enumerate(zip(gL.top_names, gR.top_names)):
        model.truss(f"DKT{gL.p}{i}", a, b, 3 * E * M.STICK_A, member="deck tie",
                    loc=f"{label} deck at x={gL.top_x[i]:.0f}", nocheck=True, group=group)
    for i in range(len(gL.top_names) - 1):
        # deck diaphragm: glued planks resist in-plane shear (equivalent diagonals)
        model.truss(f"DKD{gL.p}{i}", gL.top_names[i], gR.top_names[i + 1], 400.0,
                    member="deck diaphragm", nocheck=True, group=group)
        model.truss(f"DKE{gL.p}{i}", gR.top_names[i], gL.top_names[i + 1], 400.0,
                    member="deck diaphragm", nocheck=True, group=group)

    # ---- bottom skewer struts at every bottom node
    zb_bot = gL.zb - CHORD_H / 2
    sk_c = euler(M.BAMBOO.E, M.SKEWER_I, 2 * Y_C)
    nb_all = len(gL.bot_names)
    seat_bottom = {i % nb_all for i in seat_bottom}
    for i, (a, b) in enumerate(zip(gL.bot_names, gR.bot_names)):
        x = gL.bot_x[i]
        if i in seat_bottom:
            continue          # the bearing pedestal restrains the chords laterally here
        if bracing == "over":
            model.truss(f"BS{gL.p}{i}", a, b, M.BAMBOO.E * M.SKEWER_A, member="bottom strut",
                        loc=f"{label} bottom strut x={x:.0f}", cap_t=40.0, cap_c=sk_c,
                        mode_t="glue at skewer end", mode_c="skewer buckling", group=group)
            continue
        model.truss(f"BS{gL.p}{i}", a, b, M.BAMBOO.E * M.SKEWER_A, member="bottom strut",
                    loc=f"{label} bottom strut x={x:.0f}", cap_t=40.0, cap_c=sk_c,
                    mode_t="glue at skewer end", mode_c="skewer buckling", group=group)
        if i == 0 and s.posts in ("left", "both"):
            x += 4.0
        if i == nb_all - 1 and s.posts in ("right", "both"):
            x -= 4.0
        parts.append(skewer_piece(f"{gL.p}BS{i}", "", (x, -OUT + 0.5, zb_bot - 1.5), (x, OUT - 0.5, zb_bot - 1.5),
                                  category="brace", group=group, step=step, desc="Bottom lateral strut (skewer)",
                                  glue_area=2 * 3 * 4))
    str_EA = M.STRING.E * math.pi * M.STRING_D ** 2 / 4
    if bracing == "over":
        # struts sit ON the bottom chords under each interior top node (no webs there at chord level)
        zo = gL.zb + CHORD_H / 2 + 1.5
        xs = [x for x in gL.top_x[1:-1] if gL.bot_x[0] + 8 < x < gL.bot_x[-1] - 8]
        for k, x in enumerate(xs):
            parts.append(skewer_piece(f"{gL.p}BS{k}", "", (x, -OUT + 0.5, zo), (x, OUT - 0.5, zo),
                                      category="brace", group=group, step=step,
                                      desc="Bottom lateral strut on chords (skewer)", glue_area=2 * 3 * 4))
        for k in range(len(xs) - 1):
            for j, (ya, yb, dz) in enumerate(((-19.0, 19.0, 3.4), (19.0, -19.0, 4.7))):
                parts += string_piece(f"{gL.p}BX{k}{j}", "", [(xs[k] + 3, ya, zo + dz - 1.5), (xs[k + 1] - 3, yb, zo + dz - 1.5)],
                                      category="brace", group=group, step=step, desc="Bottom X-bracing string")
    # ---- bottom string X between consecutive bottom nodes
    for i in range(len(gL.bot_names) - 1):
        x1, x2 = gL.bot_x[i], gL.bot_x[i + 1]
        for j, (a, b, ya, yb, dz) in enumerate(((gL.bot_names[i], gR.bot_names[i + 1], -20, 20, 3.8),
                                                (gR.bot_names[i], gL.bot_names[i + 1], 20, -20, 5.1))):
            model.truss(f"BX{gL.p}{i}{j}", a, b, str_EA, mode="tension", member="bottom X string",
                        loc=f"{label} bottom bracing panel {i + 1}", cap_t=M.STRING_CAP_N, cap_c=0,
                        mode_t="knotted string tension", group=group)
            xa_ = x1 + (16 if i in seat_bottom else 3)
            xb_ = x2 - (16 if (i + 1) in seat_bottom else 3)
            if bracing == "over" or (i in seat_bottom and (i + 1) in seat_bottom):
                continue
            parts += string_piece(f"{gL.p}BX{i}{j}", "", [(xa_, ya * 0.975, zb_bot - dz), (xb_, yb * 0.975, zb_bot - dz)],
                                  category="brace", group=group, step=step, desc="Bottom X-bracing string")
    # ---- sway V frames
    every = max(1, s.sway_every)
    nb = len(gL.bot_names)
    idxs = sorted(set([0, nb - 1] + list(range(0, nb, every))))
    for i in idxs:
        xb = gL.bot_x[i]
        # nearest top nodes either side
        tl = max([k for k, x in enumerate(gL.top_x) if x <= xb + 1e-6], default=0)
        tr = min([k for k, x in enumerate(gL.top_x) if x >= xb - 1e-6], default=len(gL.top_x) - 1)
        for j, (gt, gb, kt, yt, yb) in enumerate(((gL, gR, tl, -19.4, 19.4), (gR, gL, tr, 19.4, -19.4))):
            if kt == i and False:
                continue
            model.truss(f"SW{gL.p}{i}{j}", gt.top_names[kt], gb.bot_names[i], str_EA, mode="tension",
                        member="sway string", loc=f"{label} sway frame x={xb:.0f}",
                        cap_t=M.STRING_CAP_N, cap_c=0, mode_t="knotted string tension", group=group)
            pt = (gt.top_x[kt] + (2 if kt == tl and j == 0 else -2), yt, 0.5)
            pb = (xb, yb, gL.zb + CHORD_H / 2 - 0.5)
            parts += string_piece(f"{gL.p}SW{i}{j}", "", [pt, pb], category="brace", group=group,
                                  step=step, desc="Sway-frame string")
