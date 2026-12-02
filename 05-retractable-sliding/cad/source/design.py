"""D05 - Retractable (thrust) sliding bridge.

A 604 mm deck truss with a ballasted tail rolls straight back 270 mm onto the
land on seven pairs of printed rollers.  A rack glued along one girder meshes
with a crank-driven pinion.  Closed, the span is a continuous beam on the
four front roller stations and the seat at abutment B.
"""
import numpy as np

from bridgelib import materials as M
from bridgelib.bridge import BridgeDesign, Mechanism
from bridgelib.geometry import T_translate, T_rot, pla_part, skewer_piece
from bridgelib.rig import (abutments, pedestal, leaf_trusses, line_load, plank_check, bolt_lock, cw_ballast,
                           ABUT_TOP, GAP, SEAT_Z)
from bridgelib.truss import TrussSpec, OUT, Y_C

TRAVEL = 270.0
XPN, ZPN, R_PIN = -40.0, -19.0, 9.0
RACK_Z = -10.0                       # rack pitch line (teeth down)
RACK_X0, RACK_SEG = XPN - 2 * np.pi * 1.5, 3     # a tooth gap sits over the pinion
ROLLERS = [-9.33, -108.0, -206.67, -305.33, -404.0, -502.67, -601.33]
ROLL_D = 14.0


class Design(BridgeDesign):
    id = 5
    slug = "05-retractable-sliding"
    title = "Retractable sliding bridge"
    tagline = "The whole span rolls straight back 270 mm onto the land on printed rollers (rack and pinion)."
    concept = (
        "A **retractable** (thrust) bridge does not lift or turn: the span runs back horizontally onto land, "
        "like a drawer. The 604 mm deck truss rests on printed rollers along abutment A and on a seat at B. "
        "To open, it rolls back 270 mm until its nose is behind the abutment face. A ballast box in the tail keeps "
        "the centre of gravity behind the front roller while the nose cantilevers out over the water. The opening "
        "uses no lifting energy at all; the cost is a long approach and seven roller stations on land.")
    mechanism_text = (
        "* **Rollers:** 14 mm printed flanged rollers on skewer axles in printed brackets. The bottom chords and "
        "web edges roll on them; an inner flange keeps the girder in line. The bottom bracing sits *on top* of the "
        "bottom chords so nothing hangs below them.\n"
        "* **Drive:** three printed rack segments (module 1.5) glued along the outer face of the +y girder, a 12-tooth "
        "pinion on a crank shaft. 270 mm of travel is about 4.8 crank turns.\n"
        "* **Ballast:** 2 M10 nuts in a box at the tail.")
    operation_text = ("1. Pull the nose lock bolt back into the guide on pedestal B.\n"
                      "2. Crank clockwise about 4.8 turns until the nose is behind the abutment face.\n"
                      "3. Crank back to close; push the nose bolt in.")
    lock_text = ("**Nose bolt lock** at abutment B holds the span closed. The rack and pinion holds it at any position "
                 "because there is no gravity load along the travel.")
    automation_text = ("Optional: 28BYJ-48 on the pinion shaft (very low torque, but about 2.3 min per opening at 15 rpm). "
                       "Firmware profile `BRIDGE_ID 5`.")
    assumptions = [
        "Rolling resistance coefficient 0.04 (PLA rollers on wood edges, including axle friction).",
        "Closed, every roller station that touches the span carries load (compression-only supports, solved iteratively).",
        "While retracting, the nose is a cantilever under its own weight only; stability is kept by the tail ballast (checked in the report).",
    ]
    motion_joints = 3 + len(ROLLERS)
    complexity_extra = 1

    def build(self):
        self.groups = ["fixed", "span", "pinion"]
        abutments(self, land_a=640, land_b=150, width=240)
        spec = TrussSpec(x0=-330.0, x1=262.0, n_panels=12, posts="both", top_ext=(6.0, 6.0))
        gL, gR = leaf_trusses(self, "SP", spec, "span", step=1, label="span", seat_bottom=(-1,), bracing="over")
        self.template_prefixes = ["SPR"]
        m = self.model
        pedestal(self, "ped_B", GAP + 12.0, side="B", step=5)
        seat_cap = M.WOOD_FC_PERP * 4.0 * 20.0
        roll_cap = M.WOOD_FC_PERP * 8.0 * 4.0       # line contact on chord + web edges, ~4 mm long patch
        roller_nodes = {round(x, 1): k for k, x in enumerate(gL.bot_x)}
        for g in (gL, gR):
            m.support(f"SEATB{g.p}", g.bot_names[-1], (0, 0, 1), mode="compression", member="seat", loc="seat B",
                      cap_t=0, cap_c=seat_cap, mode_c="chord crushing across the grain at the seat")
            for xr in ROLLERS[:4]:
                k = min(range(len(g.bot_x)), key=lambda i: abs(g.bot_x[i] - xr))
                m.support(f"ROL{g.p}{k}", g.bot_names[k], (0, 0, 1), mode="compression", member="roller",
                          loc=f"roller at x={xr:.0f}", cap_t=0, cap_c=roll_cap,
                          mode_c="crushing of chord/web edges on the roller")
        m.support("RACKx", gR.top_names[6], (1, 0, 0), member="rack", nocheck=True)
        m.support("FLGy1", gL.bot_names[7], (0, 1, 0), member="roller flange", nocheck=True)
        m.support("FLGy2", gL.bot_names[1], (0, 1, 0), member="roller flange", nocheck=True)

        # ---- roller stations
        h_axis = (SEAT_Z - ROLL_D / 2) - ABUT_TOP
        for i, xr in enumerate(ROLLERS):
            for sy in (-1, 1):
                yc = sy * Y_C
                br = self.add(pla_part(f"rbr{i}{sy:+d}", "", "roller_bracket", T_translate(xr, yc - sy * 0.5, ABUT_TOP),
                                       desc="Roller bracket", h_axis=h_axis, gap=10.0, cheek_t=3.0))
                br.category, br.step = "support", 5
                T = T_translate(xr, yc, SEAT_Z - ROLL_D / 2) @ (T_rot("z", 180) if sy < 0 else np.eye(4))
                ro = self.add(pla_part(f"roller{i}{sy:+d}", "", "roller", T, desc="Flanged roller 14 mm", d=ROLL_D, w=8.0, flange=1.5))
                ro.category, ro.step = "support", 5
                self.add(skewer_piece(f"raxle{i}{sy:+d}", "", (xr, yc - 9.0, SEAT_Z - ROLL_D / 2), (xr, yc + 9.0, SEAT_Z - ROLL_D / 2),
                                      desc="Roller axle", category="support", step=5))
        # ---- rack segments on the +y girder (teeth down), pinion, crank
        p = np.pi * 1.5
        for k in range(RACK_SEG):
            rk = self.add(pla_part(f"rack{k}", "", "rack", T_translate(RACK_X0 + k * 20 * p, OUT + 3.0, RACK_Z) @ T_rot("x", 180),
                                   desc="Rack segment 20T m1.5", module=1.5, n_teeth=20, thick=6.0))
            rk.category, rk.group, rk.step, rk.glue_area = "mechanism", "span", 3, 300.0
        pn = self.add(pla_part("pinion", "", "spur_gear", T_translate(XPN, OUT + 3.0, ZPN), desc="Pinion 12T m1.5",
                               module=1.5, teeth=12, thick=6.0, bore=3.1))
        pn.category, pn.step, pn.group = "mechanism", 4, "pinion"
        bb = self.add(pla_part("pinion_block", "", "bearing_block", T_translate(XPN, 43.0, ABUT_TOP), desc="Pinion bearing tower",
                               h_axis=ZPN - ABUT_TOP, w=10.0, t=8.0, base_l=22.0))
        bb.category, bb.step = "mechanism", 4
        self.add(skewer_piece("pinion_shaft", "", (XPN, OUT + 0.5, ZPN), (XPN, 66.0, ZPN), desc="Pinion shaft",
                              category="mechanism", step=4, group="pinion"))
        cr = self.add(pla_part("crank", "", "crank", T_translate(XPN, 48.5, ZPN), desc="Crank 30 mm", r=30.0))
        cr.category, cr.step, cr.group = "mechanism", 4, "pinion"
        # ---- tail ballast and nose lock
        cw_ballast(self, "tail_cw", T_translate(-300.0, 0, -4.0), 2, "span", lx=30, ly=24, lz=14)
        w_cw = (2 * M.NUT_M10_G + 6.0) * M.G
        self.extra_dead[gL.top_names[1]] = w_cw / 2
        self.extra_dead[gR.top_names[1]] = w_cw / 2
        bolt_lock(self, "nose_lock", x_leaf=262.0 - 10.0, x_fixed=262.0 + 2.0, y=OUT + 5.0, z_bore=-25.0,
                  leaf_group="span", base_z=SEAT_Z)

        line_load(self, [gL, gR])
        plank_check(self)
        m_span, c = self.group_cg("span", 0.0)
        self.cg_closed_x = float(c[0])
        crr = 0.04
        self.mech = Mechanism(crank_r=30.0, friction=0.0, const_torque=crr * m_span * M.G * R_PIN * 1.2,
                              note="Rolling resistance only; 20 % added for the gear mesh")

    def pose(self, group, s):
        if group == "span":
            return T_translate(-TRAVEL * s, 0, 0)
        if group == "pinion":
            return T_rot("y", -np.degrees(TRAVEL * s / R_PIN), about=(XPN, 0, ZPN))
        return np.eye(4)

    def input_angle(self, s):
        return np.degrees(TRAVEL * s / R_PIN)
