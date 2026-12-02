"""D03 - Vertical lift bridge.

The whole simply supported span rises 85 mm, kept level by four ropes over
pulleys on two overhead skewer axles carried by four lattice towers.  Each
rope has a counterweight box of M10 nuts on its other end.  The two axles are
coupled by a crossed string loop so both ends lift together; a crank and
ratchet on the A-end axle drive and hold it.
"""
import numpy as np

from bridgelib import materials as M
from bridgelib.bridge import BridgeDesign, Mechanism
from bridgelib.geometry import T_translate, T_rot, pla_part, skewer_piece, string_piece
from bridgelib.rig import (abutments, pedestal, leaf_trusses, line_load, plank_check, tower, cw_ballast,
                           ABUT_TOP, GAP, SEAT_Z)
from bridgelib.truss import TrussSpec, OUT

LIFT = 85.0
XP = (-12.0, GAP + 12.0)        # axle x at ends A and B
AXLE_Z = 130.0
R_P = 15.0                      # lift pulley radius
Y_P = 40.0                      # pulley / rope plane
Y_T = 70.0                      # tower centre lines
CW_TOP = 76.0                   # counterweight box top when the span is down


class Design(BridgeDesign):
    id = 3
    slug = "03-vertical-lift"
    title = "Vertical lift bridge"
    tagline = "The whole span rises 85 mm on four counterweighted ropes between four lattice towers."
    concept = (
        "A simply supported 286 mm Warren deck truss sits on printed seats at both abutments. To open, the "
        "**whole span rises vertically by 85 mm**, staying level. Four ropes (one per corner) run up to 30 mm pulleys "
        "on two overhead skewer axles and down to four **counterweight boxes**. The four towers are lattice "
        "columns of four skewers each, braced with craft sticks. Because the span stays a simple beam, it is "
        "structurally the most efficient layout. The price is the towers, eight ropes and a synchronising "
        "loop, and a fixed clearance limit set by the tower height.")
    mechanism_text = (
        "* Each end has one skewer **axle** across the top of its two towers carrying two pressed-on lift pulleys.\n"
        "* A **crossed string loop** between small sync pulleys at the middle of each axle makes the B-end axle turn "
        "opposite to the A-end axle, so both ends of the span rise together.\n"
        "* A **crank** on the A-end axle lifts the span; a **ratchet** and pawl hold it at any height. The "
        "counterweights balance about 80 % of the span weight, so the span is slightly heavy and settles back onto its seats.")
    operation_text = ("1. Turn the crank (about 1 turn, 325 deg) until the pawl holds the span at the top.\n"
                      "2. To lower: hold the crank, lift the pawl, let the span down onto its seats.")
    lock_text = ("No separate lock: gravity seats the span on the printed pedestals, and their locating lips stop it "
                 "sliding. The ratchet holds it in the raised position.")
    automation_text = ("Optional: 28BYJ-48 on the A-end axle in place of the crank (direct drive is enough, see "
                       "the torque chart). Firmware profile `BRIDGE_ID 3`.")
    assumptions = [
        "Counterweights are about 80 % of the span weight. The ropes always carry the counterweight load, so in the closed "
        "state they lift that load off the seats (modelled as upward forces at the corners).",
        "The towers carry only the rope loads (span self-weight). They are outside the live-load path and are not analysed for live load.",
        "Rope stretch and unequal rope length are adjusted with the tie-off knots during assembly (see assembly step 6).",
    ]
    motion_joints = 6
    complexity_extra = 3

    def build(self):
        self.groups = ["fixed", "span", "cwA", "cwB", "axleA", "axleB"]
        abutments(self, land_a=150, land_b=150, width=240)
        spec = TrussSpec(x0=-12.0, x1=262.0, n_panels=6, posts="both", top_ext=(6.0, 6.0))
        gL, gR = leaf_trusses(self, "SP", spec, "span", step=1, label="span", seat_bottom=(0, -1))
        self.template_prefixes = ["SPR"]
        pedestal(self, "ped_A", -12.0, side="A", step=5)
        pedestal(self, "ped_B", GAP + 12.0, side="B", step=5)
        m = self.model
        seat_cap = M.WOOD_FC_PERP * 4.0 * 20.0
        for g in (gL, gR):
            for nd, lab in ((g.bot_names[0], "A"), (g.bot_names[-1], "B")):
                m.support(f"SEAT{nd}", nd, (0, 0, 1), mode="compression", member="seat", loc=f"seat {lab}",
                          cap_t=0, cap_c=seat_cap, mode_c="chord crushing across the grain at the seat")
        m.support("SEATx", gL.bot_names[0], (1, 0, 0), member="seat lip", nocheck=True)
        m.support("SEATy", gL.bot_names[0], (0, 1, 0), member="seat lip", nocheck=True)
        m.support("SEATy2", gL.bot_names[-1], (0, 1, 0), member="seat lip", nocheck=True)

        # counterweights: ~80 % of the span weight split over four ropes
        m_span, _ = self.group_cg("span", 0.0)
        n = int(max(1, round((0.8 * m_span / 4 - 5.0) / M.NUT_M10_G)))
        self.nuts_each = n
        w_cw = (n * M.NUT_M10_G + 7.0) * M.G

        # towers, axles, pulleys
        for end, xp, grp in (("A", XP[0], "axleA"), ("B", XP[1], "axleB")):
            for sy in (-1, 1):
                tower(self, f"tower_{end}{sy:+d}", xp, sy * Y_T, ABUT_TOP, AXLE_Z + 3.0 - ABUT_TOP, step=5)
            self.add(skewer_piece(f"axle_{end}", "", (xp, -Y_T - 13.0, AXLE_Z), (xp, Y_T + 13.0 + (14 if end == "A" else 0), AXLE_Z),
                                  desc="Overhead axle (skewer)", category="mechanism", group=grp, step=5))
            for sy in (-1, 1):
                pu = self.add(pla_part(f"pulley_{end}{sy:+d}", "", "pulley", T_translate(xp, sy * Y_P, AXLE_Z),
                                       desc="Lift pulley 30 mm", d=2 * R_P, w=6.0, bore=3.1))
                pu.category, pu.step, pu.group = "mechanism", 5, grp
            sp = self.add(pla_part(f"sync_{end}", "", "pulley", T_translate(xp, 0, AXLE_Z), desc="Sync pulley 16 mm",
                                   d=16.0, w=8.0, bore=3.1))
            sp.category, sp.step, sp.group = "mechanism", 5, grp
        # crank + ratchet on the A axle (outboard of the +y tower), pawl on a lug on the tower cap
        cr = self.add(pla_part("crank", "", "crank", T_translate(XP[0], Y_T + 10.5, AXLE_Z), desc="Crank 30 mm", r=30.0))
        cr.category, cr.step, cr.group = "mechanism", 5, "axleA"
        rw = self.add(pla_part("ratchet", "", "ratchet_wheel", T_translate(XP[0], 51.0, AXLE_Z), desc="Ratchet wheel"))
        rw.category, rw.step, rw.group = "mechanism", 5, "axleA"
        lg = self.add(pla_part("pawl_lug", "", "lug", T_translate(XP[0] + 18.0, Y_T - 10.0, AXLE_Z + 12.0) @ T_rot("z", 180),
                               desc="Pawl lug (on tower cap)", L=12.0, H=12.0, t=3.0, boss_l=4.0))
        lg.category, lg.step = "mechanism", 5
        pw = self.add(pla_part("pawl", "", "pawl", T_translate(XP[0] + 18.0, 51.0, AXLE_Z + 12.0) @ T_rot("y", -150),
                               desc="Ratchet pawl", L=11.0))
        pw.category, pw.step = "mechanism", 5
        self.add(skewer_piece("pawl_pin", "", (XP[0] + 18.0, 48.5, AXLE_Z + 12.0), (XP[0] + 18.0, Y_T - 9.0, AXLE_Z + 12.0),
                              desc="Pawl pivot pin", category="mechanism", step=5))

        # crossed sync loop
        self.add(string_piece("sync1", "", [(XP[0], -2.0, AXLE_Z + 8.0), (XP[1], -2.0, AXLE_Z - 8.0)],
                              desc="Sync loop string", category="mechanism", step=6, tie_allow=60))
        self.add(string_piece("sync2", "", [(XP[0], 2.0, AXLE_Z - 8.0), (XP[1], 2.0, AXLE_Z + 8.0)],
                              desc="Sync loop string", category="mechanism", step=6, tie_allow=60))

        # lugs, lift ropes, counterweights
        top_nodes = {("A", -1): gL.top_names[0], ("A", 1): gR.top_names[0],
                     ("B", -1): gL.top_names[-1], ("B", 1): gR.top_names[-1]}
        for end, xp, sgn, cwg in (("A", XP[0], 1, "cwA"), ("B", XP[1], -1, "cwB")):
            x_rope = xp + sgn * R_P
            x_cw = xp - sgn * R_P
            for sy in (-1, 1):
                T = T_translate(x_rope, sy * OUT, 5.0) @ (T_rot("z", 180) if sy < 0 else np.eye(4))
                lg = self.add(pla_part(f"lug_{end}{sy:+d}", "", "lug", T, desc="Rope lug", L=14.0, H=14.0, t=3.0, boss_l=10.0))
                lg.category, lg.group, lg.step, lg.glue_area = "mechanism", "span", 3, 150.0
                self.dyn_string(f"rope_{end}{sy:+d}", ("span", (x_rope, sy * Y_P, 7.0)), ("fixed", (x_rope, sy * Y_P, AXLE_Z)),
                                desc="Lift rope (lug to pulley)", category="counterweight")
                cw_ballast(self, f"cw_{end}{sy:+d}", T_translate(x_cw, sy * Y_P, CW_TOP - 20.0), n, cwg, lx=22, ly=22, lz=20)
                self.dyn_string(f"cwrope_{end}{sy:+d}", (cwg, (x_cw, sy * Y_P, CW_TOP - 4.0)), ("fixed", (x_cw, sy * Y_P, AXLE_Z)),
                                desc="Counterweight rope", category="counterweight")
                self.extra_dead[top_nodes[(end, sy)]] = -w_cw      # ropes lift the corners
        line_load(self, [gL, gR])
        plank_check(self)
        self.mech = Mechanism(crank_r=30.0, friction=0.25, note="Crank on the A-end axle; 4 pulleys + sync loop")
        self.extra_dims = [("v", 300.0, -40.0, -40.0 + LIFT, "lift 85")]

    def pose(self, group, s):
        if group == "span":
            return T_translate(0, 0, LIFT * s)
        if group in ("cwA", "cwB"):
            return T_translate(0, 0, -LIFT * s)
        ang = np.degrees(LIFT * s / R_P)
        if group == "axleA":
            return T_rot("y", -ang, about=(XP[0], 0, AXLE_Z))
        if group == "axleB":
            return T_rot("y", ang, about=(XP[1], 0, AXLE_Z))
        return np.eye(4)

    def input_angle(self, s):
        return np.degrees(LIFT * s / R_P)
