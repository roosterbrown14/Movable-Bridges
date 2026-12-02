"""D08 - Counterweighted drawbridge (Dutch balance-beam type).

The leaf is hinged at its heel.  Two balance beams pivot on top of two lattice
gantry towers directly above the heel hinge; their front ends hang over the
leaf and are joined to it by vertical strings, so leaf, beams, towers and
strings form a parallelogram.  Ballast on the beams' rear arms balances about
90 % of the leaf at every angle.  A winch line pulls the rear arms down to open.
"""
import numpy as np

from bridgelib import materials as M
from bridgelib.bridge import BridgeDesign, Mechanism
from bridgelib.geometry import T_translate, T_rot, pla_part, skewer_piece, stick_piece, Box
from bridgelib.rig import (abutments, pedestal, leaf_trusses, line_load, plank_check, bolt_lock, tower, winch,
                           cw_ballast, pin_capacity, ABUT_TOP, GAP, SEAT_Z)
from bridgelib.truss import TrussSpec, OUT, Y_C

XH, ZH = -6.0, -40.0           # heel hinge
HP = 240.0                     # parallelogram height (hinge to beam pivot)
ZB = ZH + HP                   # beam pivot height
XQ = 238.0                     # string attachment on the leaf (bottom chord level)
LF = XQ - XH                   # front arm
LR = 100.0                     # rear arm
YB = 42.0                      # beam centre lines
YT = 68.0                      # tower centre lines
OPEN = 82.0
DRUM = (-150.0, -38.0)
PULLEY_Z = 20.0               # guide pulleys on the towers, under the beam pivots
DRUM_R = 8.0


class Design(BridgeDesign):
    id = 8
    slug = "08-counterweighted-drawbridge"
    title = "Counterweighted drawbridge (balance beam)"
    tagline = "Dutch-style drawbridge: overhead balance beams and strings form a parallelogram that balances the leaf at every angle."
    concept = (
        "This is the classic **Dutch balance-beam drawbridge** (like Amsterdam's Magere Brug) at model scale. The leaf "
        "is hinged at its heel. Directly above the hinge, two **balance beams** of laminated craft sticks pivot on "
        "two lattice gantry towers. The front arm of each beam (244 mm) reaches out over the leaf and is joined to it by "
        "a vertical string. Hinge, beam pivot, string and leaf form a **parallelogram**: as the leaf rises the beams turn "
        "by exactly the same angle and the strings stay vertical. Ballast on the short rear arms (100 mm) therefore "
        "balances the leaf equally well at **every** angle, which a simple counterweighted bascule cannot do. "
        "When closed, the leaf is a simply supported span (hinge plus seat). The strings carry only the "
        "ballast-induced tension, not the live load.")
    mechanism_text = (
        "* **Balance beams:** 2-ply laminated sticks (4 x 10 mm), 344 mm long, on skewer stub pivots in the tower caps. "
        "A skewer cross-tie joins the two front ends so both beams move together.\n"
        "* **Ballast:** a printed box of M10 nuts glued under each rear arm (about 80 % balance).\n"
        "* **Drive:** each rear arm has a line that runs down to a guide pulley on the inside of its tower, 60 mm below the "
        "pivot, and on to one ratchet winch on the abutment. Hauling pulls the rear arms down and the leaf up. The guide pulleys keep "
        "the pull effective all the way to 82 deg. The leaf is about 20 % nose-heavy, so it closes under gravity when paid out.")
    operation_text = ("1. Pull the nose lock bolt.\n2. Wind the winch: the rear arms come down, the leaf rises to 82 deg.\n"
                      "3. To close, lift the pawl and pay out slowly; push the nose bolt in.")
    lock_text = "**Nose bolt lock** at B. The ratchet holds the leaf open; the ballast means it never drops fast."
    automation_text = ("Optional: 28BYJ-48 on the winch axle (balanced, so direct drive is enough). Firmware profile "
                       "`BRIDGE_ID 8`.")
    assumptions = [
        "The strings are tension-only. In the closed state they carry the ballast-induced pull (pre-tension), and the beams are "
        "free to rotate on their pivots, so the live load goes to the hinge and seat.",
        "The towers are free-standing (no portal tie over the deck, because the raised leaf would hit it) and carry only the beam reactions.",
        "Beam splices: 2 plies, staggered butt joints, so 50 % of the section works in tension at a splice.",
    ]
    motion_joints = 5
    complexity_extra = 3

    def build(self):
        self.groups = ["fixed", "leaf", "beam"]
        abutments(self, land_a=200, land_b=150, width=240)
        spec = TrussSpec(x0=XH, x1=262.0, n_panels=6, posts="both", top_ext=(4.0, 6.0))
        gL, gR = leaf_trusses(self, "LF", spec, "leaf", step=1, label="leaf", seat_bottom=(-1,))
        self.template_prefixes = ["LFR"]
        m = self.model
        pin_cap, pin_mode = pin_capacity(t_boss=6.0, t_block=8.0)
        pedestal(self, "ped_B", GAP + 12.0, side="B", step=5)
        seat_cap = M.WOOD_FC_PERP * 4.0 * 20.0
        # ---- heel hinge (knuckles on the leaf, bearing blocks, stub pins) + supports
        for side, g in ((-1, gL), (1, gR)):
            mir = np.eye(4) if side > 0 else T_rot("x", 180)
            k = self.add(pla_part(f"heel_k{side:+d}", "", "hinge_knuckle", T_translate(XH, side * OUT, ZH) @ mir,
                                  desc="Heel hinge knuckle", L=20.0, H=10.0, t=2.5, side=-1, plate_dz=5.0 * side))
            k.category, k.group, k.step, k.glue_area = "mechanism", "leaf", 3, 200.0
            bb = self.add(pla_part(f"heel_b{side:+d}", "", "bearing_block", T_translate(XH, side * 42.0, ABUT_TOP),
                                   desc="Heel hinge bearing block", h_axis=ZH - ABUT_TOP, w=10.0, t=8.0, base_l=20.0))
            bb.category, bb.step = "support", 5
            self.add(skewer_piece(f"heel_pin{side:+d}", "", (XH, side * (OUT + 1.0), ZH), (XH, side * 49.0, ZH),
                                  desc="Heel hinge pin (skewer stub)", category="mechanism", step=5))
            lab = "+y" if side > 0 else "-y"
            m.support(f"HGz{side:+d}", g.bot_names[0], (0, 0, 1), member="heel hinge", loc=f"heel hinge pin ({lab})",
                      cap_t=pin_cap, cap_c=pin_cap, mode_t=pin_mode, mode_c=pin_mode)
            m.support(f"HGx{side:+d}", g.bot_names[0], (1, 0, 0), member="heel hinge", loc=f"heel hinge pin ({lab}, horizontal)",
                      cap_t=pin_cap, cap_c=pin_cap, mode_t=pin_mode, mode_c=pin_mode)
            m.support(f"SEATB{side:+d}", g.bot_names[-1], (0, 0, 1), mode="compression", member="seat", loc="seat B",
                      cap_t=0, cap_c=seat_cap, mode_c="chord crushing across the grain at the seat")
        m.support("HGy", gR.bot_names[0], (0, 1, 0), member="heel hinge", nocheck=True)

        # ---- gantry towers
        for sy in (-1, 1):
            tower(self, f"tower{sy:+d}", XH, sy * YT, ABUT_TOP, ZB + 3.0 - ABUT_TOP, step=5)
        # ---- balance beams (2-ply laminated sticks), hubs, axles, cross-tie
        x0, x1 = XH - LR - 6.0, XQ + 6.0
        from bridgelib.truss import _ply_pieces
        for sy in (-1, 1):
            for ply, off in ((0, 0.0), (1, M.STICK_USABLE / 2)):
                y = sy * (YB - 1.0 + 2.0 * ply)
                for k, (a, b) in enumerate(_ply_pieces(x0, x1, off)):
                    self.add(stick_piece(f"beam{sy:+d}_p{ply}_{k}", "", ((a + b) / 2, y, ZB), b - a, axis="x", on_edge=True,
                                         desc="Balance beam ply", category="beam", group="beam", step=4,
                                         glue_area=(b - a) * 10 * 0.5))
            T = T_translate(XH, sy * (YB + 2.0), ZB) @ (np.eye(4) if sy > 0 else T_rot("z", 180))
            hb = self.add(pla_part(f"beam_hub{sy:+d}", "", "hub_plate", T, desc="Beam pivot hub", L=24.0, H=14.0, t=3.0,
                                   boss_d=10.0, boss_l=5.0))
            hb.category, hb.group, hb.step, hb.glue_area = "mechanism", "beam", 4, 200.0
            ax = self.add(skewer_piece(f"beam_axle{sy:+d}", "", (XH, sy * (YB - 3.0), ZB), (XH, sy * (YT + 13.0), ZB),
                                       desc="Beam pivot axle (skewer stub)", category="mechanism", group="beam", step=5))
            ax.pass_through = (f"beam{sy:+d}_",)
        ft = self.add(skewer_piece("front_tie", "", (XQ, -(YB + 3.0), ZB), (XQ, YB + 3.0, ZB), desc="Beam front cross-tie",
                                   category="beam", group="beam", step=4))
        ft.pass_through = ("beam-1_", "beam+1_")
        # ---- leaf string lugs, strings
        for sy in (-1, 1):
            T = T_translate(XQ, sy * OUT, -35.0) @ (np.eye(4) if sy > 0 else T_rot("z", 180))
            lg = self.add(pla_part(f"leaf_lug{sy:+d}", "", "lug", T, desc="String lug (leaf)", L=14.0, H=14.0, t=3.0, boss_l=10.0))
            lg.category, lg.group, lg.step, lg.glue_area = "mechanism", "leaf", 3, 150.0
            self.dyn_string(f"link{sy:+d}", ("leaf", (XQ, sy * YB, -35.0)), ("beam", (XQ, sy * YB, ZB - 5.0)),
                            desc="Link string (beam to leaf)", category="mechanism")
        # ---- ballast sized from the CAD masses (about 90 % of the leaf moment + beam imbalance)
        m_leaf, c_leaf = self.group_cg("leaf", 0.0)
        m_beam, c_beam = self.group_cg("beam", 0.0)
        M_req = 0.8 * m_leaf * (c_leaf[0] - XH) + m_beam * (c_beam[0] - XH)
        n = int(max(1, round((M_req / LR / 2 - 6.0) / M.NUT_M10_G)))
        self.nuts_side = n
        from bridgelib.geometry import pla_part as _pp
        for sy in (-1, 1):
            bx = cw_ballast(self, f"cw{sy:+d}", T_translate(XH - LR + 6.0, sy * YB, ZB - 5.0 - 20.0), n, "beam", lx=30, ly=24, lz=20)
            bx.spec = ("cq", "cw_box", tuple(sorted(dict(lx=30.0, ly=24.0, lz=20.0, ears=False).items())))
            bx.glue_area = 200.0
        # ---- winch, tower guide pulleys, lines (rear arm -> guide pulley -> winch)
        from bridgelib.geometry import string_piece
        winch(self, "winch", DRUM[0], 0.0, ABUT_TOP, step=4)
        for sy in (-1, 1):
            T = T_translate(XH, sy * (YT - 12.0), PULLEY_Z) @ (T_rot("z", 180) if sy > 0 else np.eye(4))
            lg = self.add(pla_part(f"guide_lug{sy:+d}", "", "lug", T, desc="Guide pulley lug (on tower)", L=14.0, H=14.0,
                                   t=3.0, boss_l=9.0))
            lg.category, lg.step = "mechanism", 5
            self.add(skewer_piece(f"guide_axle{sy:+d}", "", (XH, sy * (YT - 13.0), PULLEY_Z), (XH, sy * (YB - 5.0), PULLEY_Z),
                                  desc="Guide pulley axle", category="mechanism", step=5))
            pu = self.add(pla_part(f"guide_pulley{sy:+d}", "", "pulley", T_translate(XH, sy * (YB - 1.5), PULLEY_Z),
                                   desc="Guide pulley 20 mm"))
            pu.category, pu.step = "mechanism", 5
            self.dyn_string(f"bridle{sy:+d}", ("beam", (XH - LR + 14.0, sy * (YB - 1.5), ZB - 2.0)),
                            ("fixed", (XH - 10.0, sy * (YB - 1.5), PULLEY_Z)),
                            desc="Winch line (rear arm to guide pulley)", allowance=60.0)
            self.add(string_piece(f"down{sy:+d}", "", [(XH - 10.0, sy * (YB - 1.5), PULLEY_Z - 2.0), (DRUM[0], sy * 9.0, DRUM[1] + DRUM_R)],
                                  desc="Winch line (guide pulley to drum)", category="mechanism", step=6, tie_allow=150.0))
        bolt_lock(self, "nose_lock", x_leaf=262.0 - 10.0, x_fixed=262.0 + 2.0, y=OUT + 5.0, z_bore=-25.0,
                  leaf_group="leaf", base_z=SEAT_Z)

        # ---- analysis: beams (frame elements), strings, ballast
        A_b, Iy, Iz = 2 * M.STICK_A, (2 * M.STICK_T) * M.STICK_W ** 3 / 12, M.STICK_W * (2 * M.STICK_T) ** 3 / 12
        Sy = (2 * M.STICK_T) * M.STICK_W ** 2 / 6
        beam_cap = dict(A=A_b, Sy=Sy, Sz=M.STICK_W * (2 * M.STICK_T) ** 2 / 6, ft=M.WOOD.ft * 0.5, fc=M.WOOD.fc,
                        fb=M.WOOD.fb * 0.5, Vcap=M.GLUE.fv * 10 * 40)
        str_EA = M.STRING.E * np.pi * M.STRING_D ** 2 / 4
        for sy, g in ((-1, gL), (1, gR)):
            bp = m.node(f"BP{sy:+d}", (XH, sy * YB, ZB))
            bf = m.node(f"BF{sy:+d}", (XQ, sy * YB, ZB))
            br = m.node(f"BR{sy:+d}", (XH - LR, sy * YB, ZB))
            bm = m.node(f"BM{sy:+d}", ((XH + XQ) / 2, sy * YB, ZB))
            for a, b in ((br, bp), (bp, bm), (bm, bf)):
                m.beam(f"BEAM{sy:+d}_{a}_{b}", a, b, M.WOOD.E, A_b, Iy, Iz, 150.0, ref=(0, 1, 0), member="balance beam",
                       loc=f"balance beam ({'+y' if sy > 0 else '-y'})", beam=beam_cap, mode_b="beam bending at a splice",
                       group="beam")
            m.fix(bp, (0, 1, 2, 3, 5))
            q = m.node(f"Q{sy:+d}", (XQ, sy * Y_C, -35.0))
            k_near = min(range(len(g.bot_x)), key=lambda i: abs(g.bot_x[i] - XQ))
            for nd in (g.bot_names[k_near], g.bot_names[k_near - 1], g.top_names[-2]):
                m.truss(f"QL{sy:+d}{nd}", q, nd, M.PLA.E * 30.0, member="link", nocheck=True, group="leaf")
            m.truss(f"STR{sy:+d}", bf, q, str_EA, mode="tension", member="link string", loc=f"link string ({'+y' if sy > 0 else '-y'})",
                    cap_t=M.STRING_CAP_N, cap_c=0, mode_t="knotted string tension", group="beam")
            self.extra_dead[f"BR{sy:+d}"] = (n * M.NUT_M10_G + 6.0) * M.G
        m.truss("QY", "Q+1", gL.bot_names[-2], 2000.0, member="link", nocheck=True)
        m.truss("QY2", "Q-1", gR.bot_names[-2], 2000.0, member="link", nocheck=True)
        m.truss("TIE", "BF+1", "BF-1", M.BAMBOO.E * M.SKEWER_A, member="cross-tie", nocheck=True)
        self.ballast_nuts = 2 * n

        line_load(self, [gL, gR])
        plank_check(self)
        self.mech = Mechanism(crank_r=30.0, friction=0.2, note="Winch bridle on the rear arms")

    def pose(self, group, s):
        if group == "leaf":
            return T_rot("y", -OPEN * s, about=(XH, 0, ZH))
        if group == "beam":
            return T_rot("y", -OPEN * s, about=(XH, 0, ZB))
        return np.eye(4)

    def _len(self, s):
        A, B = self._dyn_ends("dyn:bridle+1", s)
        return float(np.linalg.norm(B - A))

    def input_angle(self, s):
        return np.degrees((self._len(0.0) - self._len(s)) / DRUM_R)
