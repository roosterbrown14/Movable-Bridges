"""D02 - Double-leaf bascule (balanced leaves, tail hold-downs, string winches).

Two identical leaves meet at midspan.  Each pivots on stub trunnions at its
abutment; a tail behind the trunnion carries ballast nuts that balance ~90 %
of the leaf.  In service each leaf is a propped cantilever: the trunnion
pushes up, a printed hold-down presses down on the tail.  A winch line pulls
the tail down through a pulley at the bottom of the pit to open; gravity closes.
Sliding skewer bolts at midspan tie the two tips together for uneven loads.
"""
import numpy as np

from bridgelib import materials as M
from bridgelib.bridge import BridgeDesign, Mechanism
from bridgelib.geometry import T_translate, T_rot, pla_part, skewer_piece
from bridgelib.rig import (abutments, leaf_trusses, line_load, plank_check, trunnions, winch, cw_ballast,
                           ABUT_TOP, GAP, WATER)
from bridgelib.truss import TrussSpec, OUT, Y_C

ZT = -15.0
OPEN = 80.0
XA_T = -8.0                  # leaf A trunnion
XB_T = GAP + 8.0             # leaf B trunnion
X_CW_A = -80.0
PULLEY_A = (-60.0, 0.0, -120.0)
DRUM_A = (-150.0, 0.0, -38.0)
DRUM_R = 8.0


class Design(BridgeDesign):
    id = 2
    slug = "02-double-leaf-bascule"
    title = "Double-leaf bascule"
    tagline = "Two balanced leaves rise 80 deg from each abutment; tail hold-downs carry the live load."
    concept = (
        "Two 220 mm deck-truss leaves meet at midspan with a 2 mm gap. Each leaf turns on skewer stub trunnions "
        "8 mm behind its abutment face. Behind the trunnion is an 88 mm **tail** carrying a box of M10 nuts that "
        "balances about 90 % of the leaf's weight. When closed, each leaf is a **propped cantilever**: the "
        "trunnion pushes up and a printed **tail hold-down** on the abutment presses down on the tail. "
        "That is the same load path as full-size Chicago-type double-leaf bascules. Because each leaf "
        "spans only half the gap as a cantilever, the leaves are short and light, but the trunnions and hold-downs "
        "take large forces. Each abutment needs a **pit** (a slot between two blocks) for the tail to swing into.")
    mechanism_text = (
        "* Each leaf has its own **ratchet winch** on the land behind the pit. The winch line runs down to a pulley "
        "on the pit floor and up to the counterweight box under the tail. Winding in pulls the tail down, so the leaf opens.\n"
        "* The leaves are slightly nose-heavy (about 10 %), so they close under gravity when the pawl is lifted and the "
        "winch is let out under control.\n"
        "* Opening angle 80 deg; at that angle the tips are 30 mm outside the boat channel.")
    operation_text = (
        "1. Pull both midspan lock bolts back into the leaf-B guides.\n2. Wind winch A, then winch B (or both together "
        "with two people). The pawls click.\n3. To close, hold each crank, lift the pawl and let the leaf down slowly.\n"
        "4. Push the lock bolts across into the leaf-A guides.")
    lock_text = ("**Tail hold-downs** (fixed, printed) resist the live load on the tail. **Midspan lock bolts** "
                 "(two sliding skewers) transfer shear between the tips when the load is off-centre. With the "
                 "standard centred test load they carry almost nothing, because each leaf takes its own half.")
    automation_text = ("Optional: one 28BYJ-48 per winch (two ULN2003 boards). The firmware profile `BRIDGE_ID 2` "
                       "drives both motors in step.")
    assumptions = [
        "Each abutment has a pit 105 mm deep and 62 mm wide, open to the floor (two blocks with a gap), so the tail can swing down.",
        "Ballast: 4 M10 nuts per tail, about 90 % of the leaf moment (computed from the CAD masses).",
        "The midspan bolts are modelled as a vertical-shear-only coupling, so there is no arch thrust between the leaves.",
    ]
    motion_joints = 6        # 2 trunnions, 2 winches, 2 lock bolts
    complexity_extra = 2     # 2 pulley/winch lines

    def build(self):
        self.groups = ["fixed", "leafA", "leafB", "boltA", "boltB"]
        abutments(self, land_a=220, land_b=220, pit_a=(105.0, 31.0), pit_b=(105.0, 31.0))
        sA = TrussSpec(x0=-96.0, x1=124.0, n_panels=5, posts="right", top_ext=(4.0, 0.5))
        sB = TrussSpec(x0=126.0, x1=346.0, n_panels=5, posts="left", top_ext=(0.5, 4.0))
        aL, aR = leaf_trusses(self, "LA", sA, "leafA", step=1, label="leaf A")
        bL, bR = leaf_trusses(self, "LB", sB, "leafB", step=1, label="leaf B")
        self.template_prefixes = ["LAR"]
        m = self.model
        trunnions(self, aL, aR, 2, XA_T, ZT, "leafA", label="leaf A")
        trunnions(self, bL, bR, 3, XB_T, ZT, "leafB", label="leaf B")

        # ---- tail hold-downs (fixed) + analysis supports
        hd_cap = min(M.WOOD_FC_PERP * 8.0 * 9.5, 18.0 * (8 * 12 ** 2 / 6) / 10.0)
        for leaf, gs, x_tail in (("A", (aL, aR), -94.0), ("B", (bL, bR), GAP + 94.0)):
            for side, g in ((-1, gs[0]), (1, gs[1])):
                T = T_translate(x_tail, side * 35.0, ABUT_TOP) @ (T_rot("z", 180) if side < 0 else np.eye(4))
                hd = self.add(pla_part(f"holddown_{leaf}{side:+d}", "", "tail_lock", T, desc="Tail hold-down",
                                       h=12.5 - ABUT_TOP + 12.0, reach=13.0, arm_t=12.0))
                hd.category, hd.step = "lock", 5
                node = g.top_names[0] if leaf == "A" else g.top_names[-1]
                m.support(f"HD{leaf}{side:+d}", node, (0, 0, -1), mode="compression", member="tail hold-down",
                          loc=f"tail hold-down leaf {leaf} ({'+y' if side > 0 else '-y'})", cap_t=0, cap_c=hd_cap,
                          mode_c="deck crushing under the hold-down pad / pad bending")

        # ---- counterweights sized from the CAD masses (about 90 % of the leaf moment)
        mA, cA = self.group_cg("leafA", 0.0)
        arm = XA_T - X_CW_A
        box_g = 6.0
        n = int(min(4, max(1, np.floor((0.9 * mA * (cA[0] - XA_T) - box_g * arm) / (M.NUT_M10_G * arm)))))
        self.nuts_per_leaf = n
        cw_ballast(self, "cwA", T_translate(X_CW_A, 0, -4.0), n, "leafA", lx=30, ly=24, lz=14)
        cw_ballast(self, "cwB", T_translate(GAP - X_CW_A, 0, -4.0), n, "leafB", lx=30, ly=24, lz=14)
        w_cw = (n * M.NUT_M10_G + 5.0) * M.G
        self.extra_dead[aL.top_names[0]] = w_cw / 2
        self.extra_dead[aR.top_names[0]] = w_cw / 2
        self.extra_dead[bL.top_names[-1]] = w_cw / 2
        self.extra_dead[bR.top_names[-1]] = w_cw / 2

        # ---- winches, pit pulleys, winch lines
        for leaf, sign, xp, xd, grp, xcw in (("A", 1, PULLEY_A[0], DRUM_A[0], "leafA", X_CW_A),
                                             ("B", -1, GAP - PULLEY_A[0], GAP - DRUM_A[0], "leafB", GAP - X_CW_A)):
            bb = self.add(pla_part(f"pit_bracket_{leaf}", "", "bearing_block", T_translate(xp, 8.0, WATER),
                                   desc="Pit pulley bracket", h_axis=PULLEY_A[2] - WATER, w=10.0, t=6.0, base_l=24.0))
            bb.category, bb.step = "mechanism", 5
            pu = self.add(pla_part(f"pit_pulley_{leaf}", "", "pulley", T_translate(xp, 0, PULLEY_A[2]), desc="Pulley 20 mm"))
            pu.category, pu.step = "mechanism", 5
            self.add(skewer_piece(f"pit_axle_{leaf}", "", (xp, -5, PULLEY_A[2]), (xp, 13, PULLEY_A[2]),
                                  desc="Pulley axle", category="mechanism", step=5))
            winch(self, f"winch_{leaf}", xd, 0.0, ABUT_TOP, rot_z=0 if leaf == "A" else 180, step=4)
            self.dyn_string(f"line_{leaf}1", (grp, (xcw, 0.0, -4.0)), ("fixed", (xp - sign * 10.0, 0.0, PULLEY_A[2])),
                            desc="Winch line (tail to pit pulley)")
            from bridgelib.geometry import string_piece
            self.add(string_piece(f"line_{leaf}2", "", [(xp, 0.0, PULLEY_A[2] - 10.0 + 20.0 * 0 + 0.0),
                                                        (xd, 0.0, DRUM_A[2] + DRUM_R)], tie_allow=150.0,
                                  desc="Winch line (pulley to drum)", category="mechanism", step=4))

        # ---- midspan lock bolts (guides on each tip, bolt retracts into leaf B)
        for side in (-1, 1):
            y = side * (OUT + 5.0)
            ga = self.add(pla_part(f"lockA{side:+d}", "", "bolt_guide", T_translate(116.0, y, -30.0),
                                   desc="Midspan lock guide (leaf A)", L=10.0, w=10.0, h=10.0))
            ga.category, ga.group, ga.step, ga.glue_area = "lock", "leafA", 6, 100.0
            gb = self.add(pla_part(f"lockB{side:+d}", "", "bolt_guide", T_translate(134.0, y, -30.0),
                                   desc="Midspan lock guide (leaf B)", L=10.0, w=10.0, h=10.0))
            gb.category, gb.group, gb.step, gb.glue_area = "lock", "leafB", 6, 100.0
            self.add(skewer_piece(f"bolt{side:+d}", "", (113.0, y, -25.0), (139.0, y, -25.0), desc="Midspan lock bolt",
                                  category="lock", group="boltB", step=6))
        # vertical-shear coupling between the tips (no horizontal thrust)
        cap_b = 2 * M.BAMBOO.fv * M.SKEWER_A
        for side, ga_, gb_ in ((-1, aL, bL), (1, aR, bR)):
            va = m.node(f"VA{side:+d}", (125.0, side * Y_C, -15.0))
            vb = m.node(f"VB{side:+d}", (125.0, side * Y_C, -16.0))
            for nd in (ga_.top_names[-1], ga_.bot_names[-1]):
                m.truss(f"LKa{side:+d}{nd}", va, nd, M.PLA.E * 40, member="link", nocheck=True, group="leafA")
            for nd in (gb_.top_names[0], gb_.bot_names[0]):
                m.truss(f"LKb{side:+d}{nd}", vb, nd, M.PLA.E * 40, member="link", nocheck=True, group="leafB")
            m.truss(f"LOCK{side:+d}", va, vb, M.PLA.E * 40, member="midspan lock", loc=f"midspan lock bolts ({'+y' if side > 0 else '-y'})",
                    cap_t=cap_b, cap_c=cap_b, mode_t="lock bolt shear", mode_c="lock bolt shear", group="leafA")
            other_a = aR if side < 0 else aL
            other_b = bR if side < 0 else bL
            m.truss(f"VAy{side:+d}", va, other_a.top_names[-1], 2000.0, member="link", nocheck=True)
            m.truss(f"VBy{side:+d}", vb, other_b.top_names[0], 2000.0, member="link", nocheck=True)

        line_load(self, [aL, aR, bL, bR])
        plank_check(self)
        self.torque_groups = ["leafA"]
        self.mech = Mechanism(crank_r=30.0, friction=0.20, note="One winch per leaf (torque shown for one leaf)")
        self.ballast_nuts = 2 * n
        self.section_x2 = XA_T

    @staticmethod
    def _ang(s):
        return OPEN * max(0.0, (s - 0.08) / 0.92)

    def pose(self, group, s):
        if group == "leafA":
            return T_rot("y", -self._ang(s), about=(XA_T, 0, ZT))
        if group == "leafB":
            return T_rot("y", self._ang(s), about=(XB_T, 0, ZT))
        if group == "boltB":
            sl = T_translate(12.0 * min(1.0, s / 0.08), 0, 0)
            return T_rot("y", self._ang(s), about=(XB_T, 0, ZT)) @ sl
        return np.eye(4)

    def _line_len(self, s):
        A, B = self._dyn_ends("dyn:line_A1", s)
        return float(np.linalg.norm(B - A))

    def input_angle(self, s):
        return np.degrees((self._line_len(0.0) - self._line_len(s)) / DRUM_R)
