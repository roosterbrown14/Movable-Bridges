"""D04 - Centre-pivot swing bridge.

A balanced 604 mm deck truss turns 90 deg in plan on a printed turntable
placed on the bank (so the channel has no pier).  Closed, it is a two-span
continuous beam: land-end lock, pivot saddle, and the seat at abutment B.
The turntable ring gear (48T) is driven by a 12T pinion on a vertical crank shaft.
"""
import numpy as np

from bridgelib import materials as M
from bridgelib.bridge import BridgeDesign, Mechanism
from bridgelib.geometry import T_translate, T_rot, pla_part, skewer_piece
from bridgelib.rig import (abutments, pedestal, leaf_trusses, line_load, plank_check, bolt_lock,
                           ABUT_TOP, GAP, SEAT_Z)
from bridgelib.truss import TrussSpec, OUT

XPV = -40.0                         # pivot axis x
TEETH_RING, TEETH_PIN, MOD = 48, 12, 1.5
PIN_ANG = 135.0                     # pinion position angle (deg, plan) - unswept quadrant
CD = MOD * (TEETH_RING + TEETH_PIN) / 2
XPN = XPV + CD * np.cos(np.radians(PIN_ANG))
YPN = CD * np.sin(np.radians(PIN_ANG))
RACE_H = 12.0


class Design(BridgeDesign):
    id = 4
    slug = "04-central-pivot-swing"
    title = "Centre-pivot swing bridge"
    tagline = "A balanced 604 mm span turns 90 deg in plan on a printed geared turntable."
    concept = (
        "The span is pivoted at its **centre**, so the two arms balance and the turning effort is only bearing "
        "friction. To keep the 250 mm channel completely free of piers, the pivot stands on abutment A, 40 mm "
        "back from the face. The second arm swings over the land. When closed the span is a **two-span "
        "continuous beam**: lock at the land end, turntable saddle at the pivot, seat at abutment B. A load "
        "in the channel tries to lift the land end, so the land-end lock is a structural tie, not just a latch. "
        "This is the only design whose opening works by rotation in plan.")
    mechanism_text = (
        "* **Turntable:** a fixed printed race (greased ring, 60 mm) with a skewer king-pin; the rotating table "
        "is a 48-tooth module-1.5 ring gear with a saddle that holds both bottom chords.\n"
        "* **Drive:** a 12-tooth pinion on a vertical skewer shaft, crank on top above deck level. 4:1, so one crank "
        "turn swings the span 90 deg.\n"
        "* The pinion stands in the one quadrant the span never sweeps through.")
    operation_text = ("1. Pull both lock bolts (land end and abutment B) back into their fixed guides.\n"
                      "2. Turn the crank one full turn anticlockwise (seen from above); the span swings 90 deg.\n"
                      "3. Reverse to close, then push both bolts in.")
    lock_text = ("Two sliding **bolt locks**. The land-end bolt is a structural tie: under a channel load it "
                 "resists the uplift of the land arm, and its shear capacity is checked in the analysis. The B-end bolt "
                 "stops the span swinging and centres it on the seat.")
    automation_text = ("Optional: 28BYJ-48 driving the pinion shaft directly (needs very little torque). "
                       "Firmware profile `BRIDGE_ID 4`.")
    assumptions = [
        "Abutment A is long enough (420 mm) for the land arm and the land-end pedestal; the arms overhang the sides of the test blocks when open.",
        "Turntable friction coefficient 0.15 (greased PLA on PLA) at a 27 mm mean race radius.",
        "Open, each arm is a 300 mm cantilever under its own weight only. Nobody walks on an open swing bridge, so that case is not analysed for live load.",
    ]
    motion_joints = 4
    complexity_extra = 1

    def build(self):
        self.groups = ["fixed", "span", "pinion"]
        abutments(self, land_a=420, land_b=150, width=240)
        spec = TrussSpec(x0=-342.0, x1=262.0, n_panels=12, posts="both", top_ext=(6.0, 6.0))
        gL, gR = leaf_trusses(self, "SP", spec, "span", step=1, label="span", seat_bottom=(0, 6, 7, 13))
        self.template_prefixes = ["SPR"]
        m = self.model
        pedestal(self, "ped_B", GAP + 12.0, side="B", step=5)
        pedestal(self, "ped_land", -342.0, side="A", step=5)
        seat_cap = M.WOOD_FC_PERP * 4.0 * 20.0
        bolt_cap = M.BAMBOO.fv * M.SKEWER_A
        for g in (gL, gR):
            m.support(f"SEATB{g.p}", g.bot_names[-1], (0, 0, 1), mode="compression", member="seat", loc="seat B",
                      cap_t=0, cap_c=seat_cap, mode_c="chord crushing across the grain at the seat")
            m.support(f"LAND{g.p}", g.bot_names[0], (0, 0, 1), member="land lock", loc="land-end lock bolt",
                      cap_t=bolt_cap, cap_c=seat_cap, mode_t="lock bolt shear (land arm uplift)",
                      mode_c="chord crushing at the land seat")
            for k in (6, 7):
                m.support(f"PIV{g.p}{k}", g.bot_names[k], (0, 0, 1), mode="compression", member="pivot saddle",
                          loc="turntable saddle", cap_t=0, cap_c=M.WOOD_FC_PERP * 4.0 * 30.0,
                          mode_c="chord crushing on the turntable saddle")
        m.support("PIVx", gL.bot_names[6], (1, 0, 0), member="king pin", nocheck=True)
        m.support("PIVy", gL.bot_names[6], (0, 1, 0), member="king pin", nocheck=True)
        m.support("PIVy2", gL.bot_names[7], (0, 1, 0), member="king pin", nocheck=True)

        # ---- turntable
        tb = self.add(pla_part("turntable_base", "", "turntable_base", T_translate(XPV, 0, ABUT_TOP),
                               desc="Turntable fixed race", d=60.0, h=RACE_H, flange_d=62.0, flange_t=3.0))
        tb.category, tb.step = "mechanism", 5
        tt = self.add(pla_part("turntable_top", "", "turntable_top", T_translate(XPV, 0, ABUT_TOP + RACE_H),
                               desc="Turntable ring gear 48T + saddle", module=MOD, teeth=TEETH_RING, thick=5.0,
                               saddle_w=57.0, saddle_l=60.0))
        tt.category, tt.step, tt.group, tt.glue_area = "mechanism", 3, "span", 400.0
        self.add(skewer_piece("king_pin", "", (XPV, 0, ABUT_TOP + 0.5), (XPV, 0, ABUT_TOP + RACE_H + 10.5),
                              desc="King pin (skewer)", category="mechanism", step=5))
        # ---- pinion, vertical shaft, crank
        zg = ABUT_TOP + RACE_H + 2.5
        ps = self.add(pla_part("pinion_stand", "", "pinion_stand", T_translate(XPN, YPN, ABUT_TOP), desc="Pinion shaft stand", base=18.0,
                               h=RACE_H - 1.0))
        ps.category, ps.step = "mechanism", 4
        pn = self.add(pla_part("pinion", "", "spur_gear", T_translate(XPN, YPN, zg) @ T_rot("x", 90),
                               desc="Pinion 12T m1.5", module=MOD, teeth=TEETH_PIN, thick=5.0, bore=3.1))
        pn.category, pn.step, pn.group = "mechanism", 4, "pinion"
        self.add(skewer_piece("pinion_shaft", "", (XPN, YPN, ABUT_TOP + 3.5), (XPN, YPN, 44.0), desc="Vertical crank shaft",
                              category="mechanism", step=4, group="pinion"))
        cr = self.add(pla_part("crank", "", "crank", T_translate(XPN, YPN, 26.0) @ T_rot("x", 90),
                               desc="Crank 30 mm", r=30.0))
        cr.category, cr.step, cr.group = "mechanism", 4, "pinion"
        # ---- locks
        bolt_lock(self, "land_lock", x_leaf=-342.0 + 10.0, x_fixed=-342.0 - 2.0, y=OUT + 5.0, z_bore=-25.0,
                  leaf_group="span", base_z=SEAT_Z)
        bolt_lock(self, "nose_lock", x_leaf=262.0 - 10.0, x_fixed=262.0 + 2.0, y=OUT + 5.0, z_bore=-25.0,
                  leaf_group="span", base_z=SEAT_Z)

        line_load(self, [gL, gR])
        plank_check(self)
        m_span, _ = self.group_cg("span", 0.0)
        mu, r_eff = 0.15, 27.0
        self.mech = Mechanism(crank_r=30.0, friction=0.0,
                              const_torque=mu * m_span * M.G * r_eff / (TEETH_RING / TEETH_PIN) * 1.25,
                              note="Turntable friction only (balanced span); 25 % added for gear friction")
        self.section_x2 = XPV

    def pose(self, group, s):
        if group == "span":
            return T_rot("z", 90.0 * s, about=(XPV, 0, 0))
        if group == "pinion":
            return T_rot("z", -90.0 * s * TEETH_RING / TEETH_PIN, about=(XPN, YPN, 0))
        return np.eye(4)

    def input_angle(self, s):
        return 90.0 * s * TEETH_RING / TEETH_PIN
