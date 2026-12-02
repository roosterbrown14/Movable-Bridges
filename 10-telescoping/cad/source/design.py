"""D10 - Three-stage telescoping bridge.

Three nested box beams of craft sticks.  Stage 1 is fixed on the land; stage 2
slides inside it and stage 3 inside stage 2.  Extended, stage 3's tip rests on
the seat at abutment B; retracted, all three nest inside stage 1, behind the
abutment face.  A crane-boom cable system makes stage 3 move twice as far as
stage 2, so one winch drives both.  Overlaps carry load through printed slider
pads (modelled as compression-only contacts at the top and bottom of each
overlap end).
"""
import numpy as np

from bridgelib import materials as M
from bridgelib.bridge import BridgeDesign, Mechanism
from bridgelib.geometry import (Part, Box, T_translate, T_rot, pla_part, skewer_piece, string_piece)
from bridgelib.rig import (abutments, pedestal, plank_check, bolt_lock, winch, ABUT_TOP, GAP)
from bridgelib.truss import _ply_pieces

# stage: (x0 extended, length, outer width, box height, bottom z, bottom slot)
ST = {
    "s1": (-210.0, 200.0, 69.0, 58.0, -40.0, 5.0),
    "s2": (-70.0, 200.0, 63.0, 46.0, -35.0, 9.0),
    "s3": (70.0, 200.0, 57.0, 34.0, -30.0, 3.0),
}
TRAVEL = {"s2": 140.0, "s3": 280.0}
DRUM = (-245.0, -41.0)
DRUM_R = 8.0
ZC_E, ZC_R = -49.0, -53.0        # extend / retract cable levels under stage 1


def section(W, H, slot):
    """Box-beam section properties (mm units) of a stage (excluding deck planks)."""
    bf_top = W - 4.0
    bf_bot = W - 4.0 - slot
    d = H / 2 - 2.0
    A_f = (bf_top + bf_bot) * 4.0
    A_w = 2 * 2.0 * (H - 8.0)
    A = A_f + A_w
    Iy = (bf_top + bf_bot) * 4.0 * d ** 2 + 2 * (2.0 * (H - 8.0) ** 3 / 12)
    Iz = (4.0 * bf_top ** 3 / 12 + 4.0 * bf_bot ** 3 / 12) + 2 * (2.0 * (H - 8.0)) * (W / 2 - 1) ** 2
    Aenc = (W - 2) * (H - 4)
    J = 4 * Aenc ** 2 / (2 * (W - 2) / 4.0 + 2 * (H - 4) / 2.0)
    Q = bf_top * 4.0 * d
    return dict(A=A, Iy=Iy, Iz=Iz, J=J, Sy=Iy / (H / 2), Sz=Iz / (W / 2), Vcap=M.GLUE.fv * 8.0 * Iy / Q,
                Tcap=2 * Aenc * M.GLUE.fv * 4.0)


class Design(BridgeDesign):
    id = 10
    slug = "10-telescoping"
    title = "Telescoping bridge (3 stages)"
    tagline = "Three nested box-beam stages slide into each other; stage 3 travels twice as far as stage 2."
    concept = (
        "A **telescoping** bridge shortens itself instead of lifting or turning. Three box beams nest like a telescope. "
        "Stage 1 (69 x 60 mm) is fixed on the land on two pedestals and held down at its rear. Stage 2 (63 x 48) "
        "slides inside it, and stage 3 (57 x 36, the 57 mm deck) slides inside stage 2. Extended, the stages overlap by "
        "60 mm and stage 3's tip rests on the seat at B. Retracted, everything nests inside stage 1, entirely behind the "
        "abutment face. Each overlap is a moment connection made of two pairs of slider pads (front-bottom and "
        "rear-top). It is the heaviest design because the stages must be hollow and closed, but the channel is left "
        "completely clear with nothing raised.")
    mechanism_text = (
        "* **Cables:** extend cable E1 runs from the winch drum, round a pulley under stage 1's front and back to stage 2's "
        "rear lug. Retract cable R1 runs from the drum straight to the same lug, wound the opposite way. Stage 3 is "
        "slaved to stage 2 by cables E2 (anchored at stage 1's front, round a pulley under stage 2's front, to stage 3's rear) "
        "and R2 (same anchor, round a pulley under stage 2's rear, to stage 3's rear). Result: stage 3 always moves exactly twice as "
        "far as stage 2.\n"
        "* All cables run under stage 1. The lugs reach them through slots in the bottom flanges.\n"
        "* Pads: 1 mm printed PLA slider pads, greased.")
    operation_text = ("1. Pull the nose bolt at B.\n2. Wind the winch (about 2.8 turns) to retract; stage 3 disappears "
                      "into stage 2, and both into stage 1.\n3. Reverse to extend until stage 3 sits on the B seat; push the nose bolt in.")
    lock_text = ("**Nose bolt** at B on stage 3. The winch ratchet holds the stages against the cables; "
                 "**rear hold-down bolt** on stage 1's rear pedestal resists the uplift caused by the cantilevered stages.")
    automation_text = ("Optional: 28BYJ-48 on the winch axle (friction-only load). Firmware profile `BRIDGE_ID 10`.")
    assumptions = [
        "Stage flanges: 2 plies of longitudinal sticks with staggered butt joints (50 % effective in tension at a splice). "
        "Webs: vertical stick slats glued to the flange edges. The deck planks on each stage carry wheel/foot loads across the grain.",
        "Slider pads are 1 mm thick, which leaves no vertical play; sand to fit. Each overlap end has top and bottom contacts, "
        "solved as compression-only.",
        "Pad friction coefficient 0.25 (greased PLA on wood); pulley losses add 10 % per pulley.",
    ]
    motion_joints = 6
    complexity_extra = 4

    def pose(self, group, s):
        if group in TRAVEL:
            return T_translate(-TRAVEL[group] * s, 0, 0)
        return np.eye(4)

    # ------------------------------------------------------------------ stage CAD
    def _stage(self, key, step):
        x0, L, W, H, zb, slot = ST[key]
        x1 = x0 + L
        g = key
        P = M.STICK_T
        def flange(zbase, lanes, label, glue):
            for ply in (0, 1):
                off = 0.0 if ply == 0 else M.STICK_USABLE / 2
                for li, y in enumerate(lanes):
                    for k, (a, b) in enumerate(_ply_pieces(x0, x1, off)):
                        self.add(Part(f"{key}_{label}{ply}_{li}_{k}", "", "wood", Box(b - a, 10.0, P),
                                      T_translate((a + b) / 2, y, zbase + P / 2 + ply * P), desc=f"Stage {key[-1]} {label} flange stick",
                                      category="flange", group=g, step=step, cut_len=b - a, glue_area=(b - a) * 10 * 0.5))
        inner = W - 4.0
        n_top = int(inner // 10)
        gap_t = (inner - 10 * n_top) / max(n_top - 1, 1)
        top_lanes = [-inner / 2 + 5 + i * (10 + gap_t) for i in range(n_top)]
        n_side = int((inner - slot) // 20)
        span = (inner - slot) / 2
        gap_b = (span - 10 * n_side) / max(n_side, 1)
        bot_lanes = []
        for sgn in (-1, 1):
            for i in range(n_side):
                bot_lanes.append(sgn * (slot / 2 + gap_b / 2 + 5 + i * (10 + gap_b)))
        flange(zb, bot_lanes, "bottom", True)
        flange(zb + H - 4.0, top_lanes, "top", True)
        hs = H - 8.0
        n_sl = int(L // 10.4)
        for sgn in (-1, 1):
            for i in range(n_sl):
                x = x0 + 5.2 + i * 10.4
                self.add(Part(f"{key}_web{sgn:+d}_{i}", "", "wood", Box(10.0, P, hs), T_translate(x, sgn * (W / 2 - 1.0), zb + 4.0 + hs / 2),
                              desc=f"Stage {key[-1]} web slat", category="web", group=g, step=step, cut_len=hs, glue_area=2 * 4 * 10))
        n_pl = int(L // 10.2)
        for i in range(n_pl):
            x = x0 + 5.1 + i * 10.2
            self.add(Part(f"{key}_plank{i}", "", "wood", Box(10.0, 57.0 if key == "s3" else W, P), T_translate(x, 0, zb + H + P / 2),
                          desc=f"Stage {key[-1]} deck plank" if key != "s3" else "Deck plank (half stick)",
                          category="deck", group=g, step=step + 1, cut_len=57.0 if key == "s3" else W, glue_area=2 * 10 * 4))

    # ------------------------------------------------------------------ build
    def build(self):
        self.groups = ["fixed", "s1", "s2", "s3"]
        abutments(self, land_a=300, land_b=150, width=220)
        for key, step in (("s1", 1), ("s2", 1), ("s3", 1)):
            self._stage(key, step)
        for p in self.parts:
            if p.group == "s1":
                p.group = "fixed"
        # pedestals: two narrow blocks per station (the cables run between them)
        for x in (-200.0, -20.0):
            for sy in (-1, 1):
                pedestal(self, f"ped{x:.0f}{sy:+d}", x, side="A", lip=False, w=16.0, y=sy * 26.0, top=-40.0, step=5)
        pedestal(self, "ped_B", GAP + 12.0, side="B", step=5, top=-30.0, lip=False)
        # slider pads: front (on the outer stage) and rear (on the inner stage), top and bottom, both sides
        pads = []
        for outer, inner in (("s1", "s2"), ("s2", "s3")):
            xo0, Lo, Wo, Ho, zbo, _ = ST[outer]
            xi0, Li, Wi, Hi, zbi, _ = ST[inner]
            xf = xo0 + Lo - 8.0          # front contact x (outer stage front)
            xr = xi0 + 8.0               # rear contact x (inner stage rear)
            yp = Wi / 2 - 8.0
            z_ob, z_ot = zbo + 4.0, zbo + Ho - 4.0          # outer inner faces (bottom flange top, top flange bottom)
            z_ib, z_it = zbi, zbi + Hi + 2.0                # inner outer faces (bottom, plank top)
            go = "fixed" if outer == "s1" else outer
            for sy in (-1, 1):
                for x, zc, grp, nm in ((xf, z_ob + 0.5, go, "fb"), (xf, z_ot - 0.5, go, "ft"),
                                       (xr, z_ib - 0.5, inner, "rb"), (xr, z_it + 0.5, inner, "rt")):
                    pd = self.add(pla_part(f"pad_{inner}_{nm}{sy:+d}", "", "slider_pad", T_translate(x, sy * yp, zc - 0.5),
                                           desc="Slider pad 16 x 16 x 1", lx=16.0, ly=16.0, t=1.0, lip=0.0))
                    pd.category, pd.group, pd.step, pd.glue_area = "mechanism", grp, 3, 256.0
            pads.append((outer, inner, xf, xr, yp, z_ob, z_ot, z_ib, z_it))
        # cable lugs + pulleys under the stages
        lugs = {}
        for name, key, x, z_top in (("P1", "fixed", -14.0, -40.0), ("L2r", "s2", -62.0, -35.0), ("P2", "s2", 110.0, -35.0),
                                    ("L3r", "s3", 92.0, -30.0)):
            h = z_top - (-56.0)
            lg = self.add(pla_part(f"lug_{name}", "", "bolt_guide", T_translate(x, 0, -56.0), desc="Cable lug (through the flange slot)",
                                   L=12.0, w=2.6, h=h, bore=3.1, bore_z=4.0))
            lg.category, lg.group, lg.step, lg.glue_area = "mechanism", key, 3, 60.0
            lugs[name] = (key, x)
        for name in ("P1", "P2"):
            key, x = lugs[name]
            pu = self.add(pla_part(f"pulley_{name}", "", "pulley", T_translate(x, 4.6, -52.0), desc="Cable pulley 12 mm",
                                   d=12.0, w=5.0, bore=3.1))
            pu.category, pu.group, pu.step = "mechanism", key, 3
            self.add(skewer_piece(f"axle_{name}", "", (x, -3.0, -52.0), (x, 9.0, -52.0), desc="Pulley axle",
                                  category="mechanism", group=key, step=3))
        # winch + cables
        winch(self, "winch", DRUM[0], 0.0, ABUT_TOP, step=4, h_axis=DRUM[1] - ABUT_TOP)
        self.dyn_string("E1", ("s2", (-62.0, 4.6, ZC_E)), ("fixed", (-14.0 - 6.0, 4.6, ZC_E)), desc="Extend cable E1 (pulley to stage 2)")
        self.add(string_piece("E1d", "", [(-14.0 + 6.0, 4.6, ZC_E - 3), (DRUM[0] + 4, 4.6, DRUM[1] + DRUM_R)],
                              desc="Extend cable E1 (drum to pulley)", category="mechanism", step=6, tie_allow=150))
        self.dyn_string("R1", ("s2", (-62.0, -1.5, ZC_R)), ("fixed", (DRUM[0] + 4, -4.0, DRUM[1] - DRUM_R)),
                        desc="Retract cable R1 (drum to stage 2)", allowance=150.0)
        self.dyn_string("E2a", ("fixed", (-14.0, 1.5, ZC_E + 2)), ("s2", (110.0 - 6.0, 4.6, ZC_E + 2)), desc="Slave cable E2")
        self.dyn_string("E2b", ("s2", (110.0 - 6.0, 4.6, ZC_E + 4)), ("s3", (92.0, 1.5, ZC_E + 4)), desc="Slave cable E2")
        self.dyn_string("R2a", ("fixed", (-14.0, -1.5, ZC_R)), ("s2", (-62.0 + 6.0, -1.5, ZC_R)), desc="Slave cable R2")
        self.dyn_string("R2b", ("s2", (-62.0 + 6.0, -1.5, ZC_R + 2)), ("s3", (92.0, -1.5, ZC_R + 2)), desc="Slave cable R2")
        # nose lock on stage 3's end face (inside its outline, so it can retract with the stage)
        bolt_lock(self, "nose_lock", x_leaf=275.0, x_fixed=287.0, y=0.0, z_bore=-25.0, leaf_group="s3",
                  base_z=ABUT_TOP, leaf_base_z=-30.0)

        # ------------------------------------------------------------------ analysis model
        m = self.model
        props = {k: section(W, H, slot) for k, (x0, L, W, H, zb, slot) in ST.items()}
        zc = {k: ST[k][4] + ST[k][3] / 2 for k in ST}
        xs = {"s1": [-210.0, -200.0, -62.0, -20.0, -18.0, -10.0],
              "s2": [-70.0, -62.0, -18.0, 30.0, 78.0, 122.0, 130.0],
              "s3": [70.0, 78.0, 122.0, 125.0, 170.0, 220.0, 262.0, 270.0]}
        for k, xl in xs.items():
            pr = props[k]
            cap = dict(A=pr["A"], Sy=pr["Sy"], Sz=pr["Sz"], ft=M.WOOD.ft * 0.5, fc=M.WOOD.fc, fb=M.WOOD.ft * 0.5,
                       Vcap=pr["Vcap"], Tcap=pr["Tcap"])
            for i, x in enumerate(xl):
                m.node(f"{k}_{x:.0f}", (x, 0, zc[k]))
            for a, b in zip(xl[:-1], xl[1:]):
                m.beam(f"{k}B{a:.0f}", f"{k}_{a:.0f}", f"{k}_{b:.0f}", M.WOOD.E, pr["A"], pr["Iy"], pr["Iz"], pr["J"],
                       ref=(0, 0, 1), member=f"stage {k[-1]} box beam", loc=f"stage {k[-1]} box beam (x={0.5 * (a + b):.0f})",
                       beam=cap, mode_b="box-beam bending (flange splice) / web glue shear", group=k)
        stiff = dict(E=M.PLA.E * 10, A=400.0, Iy=2e4, Iz=2e4, J=2e4)
        pad_cap = M.WOOD_FC_PERP * 16 * 16
        for (outer, inner, xf, xr, yp, z_ob, z_ot, z_ib, z_it) in pads:
            for xcon, tag in ((xf, "front"), (xr, "rear")):
                for sy in (-1, 1):
                    for zo, zi, lab in ((z_ob, z_ib, "bottom"), (z_ot, z_it, "top")):
                        no = m.node(f"C{outer}{xcon:.0f}{sy:+d}{lab}o", (xcon, sy * yp, zo))
                        ni = m.node(f"C{inner}{xcon:.0f}{sy:+d}{lab}i", (xcon, sy * yp, zi))
                        m.beam(f"ARMo{no}", f"{outer}_{xcon:.0f}", no, stiff["E"], stiff["A"], stiff["Iy"], stiff["Iz"], stiff["J"],
                               ref=(1, 0, 0), member="contact arm", nocheck=True, group=outer)
                        m.beam(f"ARMi{ni}", f"{inner}_{xcon:.0f}", ni, stiff["E"], stiff["A"], stiff["Iy"], stiff["Iz"], stiff["J"],
                               ref=(1, 0, 0), member="contact arm", nocheck=True, group=inner)
                        m.truss(f"PAD{inner}{xcon:.0f}{sy:+d}{lab}", no, ni, M.PLA.E * 256.0, mode="compression",
                                member="slider pad", loc=f"{tag} {lab} slider pads, stage {inner[-1]} in {outer[-1]}",
                                cap_t=0, cap_c=pad_cap, mode_c="flange crushing across the grain under the pad")
        # supports: stage 1 on two pedestals (rear bolted), stage 3 on seat B; x / y guidance of the sliding stages
        bolt_cap = M.BAMBOO.fv * M.SKEWER_A
        m.support("S1rear", "s1_-200", (0, 0, 1), member="hold-down", loc="stage 1 rear pedestal (hold-down bolt)",
                  cap_t=bolt_cap, cap_c=pad_cap * 2, mode_t="hold-down bolt shear (uplift)", mode_c="flange crushing on pedestal")
        m.support("S1front", "s1_-20", (0, 0, 1), mode="compression", member="pedestal", loc="stage 1 front pedestals",
                  cap_t=0, cap_c=pad_cap * 2, mode_c="flange crushing on pedestal")
        m.support("SEATB", "s3_262", (0, 0, 1), mode="compression", member="seat", loc="seat B",
                  cap_t=0, cap_c=M.WOOD_FC_PERP * 50 * 10, mode_c="flange crushing at the seat")
        m.fix("s1_-200", (0, 1, 3, 4, 5))
        m.fix("s1_-20", (1,))
        for k, a, b in (("s2", "s2_-62", "s2_122"), ("s3", "s3_78", "s3_262")):
            m.support(f"{k}x", a, (1, 0, 0), member="cable", nocheck=True)
            m.support(f"{k}y1", a, (0, 1, 0), member="guide", nocheck=True)
            m.support(f"{k}y2", b, (0, 1, 0), member="guide", nocheck=True)
        self.load_nodes = [("s3_125", 1.0)]
        plank_check(self, span=ST["s3"][2] - 2.0)
        # friction torque: pads carry the weight of stages 2 and 3; stage 3 moves twice as far
        m2, _ = self.group_cg("s2", 0.0)
        m3, _ = self.group_cg("s3", 0.0)
        F = 0.25 * (m2 + 2 * m3) * M.G * 1.1 ** 3
        self.mech = Mechanism(crank_r=30.0, friction=0.0, const_torque=F * DRUM_R,
                              note="Pad friction 0.25 x stage weights (stage 3 doubled by the cable ratio) + pulleys")
        self.template_spec = (("web", "flange"), ("s3",), (0, 2), "D10 stage 3 side elevation 1:1")
        self.section_x2 = -40.0

    def _len(self, s):
        A, B = self._dyn_ends("dyn:R1", s)
        return float(np.linalg.norm(B - A))

    def input_angle(self, s):
        return np.degrees((self._len(0.0) - self._len(s)) / DRUM_R)
