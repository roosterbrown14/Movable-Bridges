"""D06 - Rolling bascule (Scherzer type).

The leaf has no fixed hinge: printed toothed segments (pitch radius 55 mm)
glued to the heel roll back along printed racks on abutment A as the leaf
rises.  Opening 80 deg rolls the heel back 77 mm, which moves the raised leaf
away from the channel.  A ballast box hangs between the segments; a winch line
pulls it back to open, and gravity closes.
"""
import numpy as np

from bridgelib import materials as M
from bridgelib.bridge import BridgeDesign, Mechanism
from bridgelib.geometry import T_translate, T_rot, pla_part, skewer_piece
from bridgelib.rig import (abutments, pedestal, leaf_trusses, line_load, plank_check, bolt_lock, cw_ballast, winch,
                           ABUT_TOP, GAP, SEAT_Z)
from bridgelib.truss import TrussSpec, OUT

XC, ZC = -20.0, 3.5          # roll centre (closed)
R = 55.0                     # segment pitch radius (module 2, 55 teeth)
MOD = 2.0
OPEN = 80.0
SEG_ROT = 1.636              # rotate the segment so a tooth gap sits at the contact point
TRACK_Z = ZC - R
CW_PIN = (-60.0, -10.0)      # ballast pin through both segments (closed, x, z)
DRUM = (-175.0, ZC - 8.0)    # drum top level with the roll centre: the line pulls the roll centre straight back
DRUM_R = 8.0
N_CW = 6


class Design(BridgeDesign):
    id = 6
    slug = "06-rolling-bascule"
    title = "Rolling bascule (Scherzer)"
    tagline = "The leaf rolls back on toothed segments as it rises 80 deg; no fixed hinge."
    concept = (
        "In a **rolling bascule** the leaf has no trunnion. Its heel is shaped as a circular segment that rolls "
        "along a flat track, so as the leaf rises it also moves back from the channel. Two printed toothed segments "
        "(pitch radius 55 mm) are glued to the outer faces of the heel and mesh with printed racks on abutment A, "
        "so they cannot slip. When closed, the segments sit on the racks and the nose rests on the seat at B: "
        "structurally a simply supported span with a rocking support. Opening 80 deg rolls the heel back 77 mm, "
        "which keeps the raised leaf well out of the channel.")
    mechanism_text = (
        "* **Segments and racks:** module 2; the rack tooth phase is set so a rack tooth sits in a segment gap at the "
        "contact point.\n"
        f"* **Ballast:** a box with {N_CW} M10 nuts hangs on a skewer through both segments behind the heel (about 20 % of the "
        "leaf moment, enough to lighten the pull and keep the winch line taut).\n"
        "* **Drive:** a two-leg winch line (bridle) is tied to skewer stubs at the two segment centres, which always move "
        "straight back by R x angle. A winch on a pedestal level with the roll centre pulls them back, which rolls the leaf "
        "open with a nearly constant pull. Paying out lets the nose-heavy leaf roll closed.")
    operation_text = ("1. Pull the nose lock bolt.\n2. Wind the winch (about 1.5 turns); the leaf rolls back and up.\n"
                      "3. Lift the pawl and pay out slowly to close; push the nose bolt in.")
    lock_text = ("**Nose bolt lock** at B. The racks' end teeth act as travel stops, and the ratchet holds the leaf open.")
    automation_text = ("Optional: 28BYJ-48 directly on the winch axle (peak about 15 N mm, half the motor's usable torque). "
                       "Firmware profile `BRIDGE_ID 6`.")
    assumptions = [
        "Rolling without slip (teeth) about the instantaneous contact point; the closed-state contact is modelled as "
        "a compression-only vertical support plus a horizontal tooth reaction.",
        "The segment plates are glued to the heel post and top chord over about 880 mm2 per side.",
        "Ballast is partial (about 20 %); a full-size Scherzer bridge would be fully balanced, but that needs about 25 nuts here.",
    ]
    motion_joints = 3
    complexity_extra = 2

    def build(self):
        self.groups = ["fixed", "leaf"]
        abutments(self, land_a=220, land_b=150, width=240)
        spec = TrussSpec(x0=-40.0, x1=262.0, n_panels=6, posts="both", top_ext=(4.0, 6.0))
        gL, gR = leaf_trusses(self, "LF", spec, "leaf", step=1, label="leaf", seat_bottom=(-1,))
        self.template_prefixes = ["LFR"]
        m = self.model
        pedestal(self, "ped_B", GAP + 12.0, side="B", step=5)
        seat_cap = M.WOOD_FC_PERP * 4.0 * 20.0
        # ---- segments, racks
        gx, gz = CW_PIN[0] - XC, CW_PIN[1] - ZC
        ph = np.radians(SEG_ROT)        # express the pin hole in the (rotated) segment frame
        cwx, cwz = gx * np.cos(ph) - gz * np.sin(ph), gx * np.sin(ph) + gz * np.cos(ph)
        p = np.pi * MOD
        rack_x0 = XC - 14.5 * p
        tooth_cap = 2 * 18.0 * 5.0 * 2.5     # PLA tooth root shear, 2 teeth in contact, across layers
        plate_cap = M.GLUE.fv * 880.0
        for sy, g in ((-1, gL), (1, gR)):
            y = sy * (OUT + 2.5)
            sg = self.add(pla_part(f"segment{sy:+d}", "", "segment_girder",
                                   T_translate(XC, y, ZC) @ T_rot("y", SEG_ROT),
                                   desc="Rolling segment R55 m2 (toothed)", R=R, angle_deg=95.0, module=MOD, thick=5.0,
                                   arm=40.0, holes=((cwx, cwz),)))
            sg.category, sg.group, sg.step, sg.glue_area = "mechanism", "leaf", 3, 880.0
            rk = self.add(pla_part(f"track{sy:+d}", "", "rack", T_translate(rack_x0, y, TRACK_Z),
                                   desc="Track rack 15T m2", module=MOD, n_teeth=15, thick=5.0))
            rk.category, rk.step = "support", 5
            # analysis: contact node under the segment, linked to the heel
            cn = m.node(f"CT{sy:+d}", (XC, sy * 24.5, TRACK_Z))
            for nd in (g.top_names[0], g.bot_names[0], g.top_names[1]):
                m.truss(f"SEG{sy:+d}{nd}", cn, nd, M.PLA.E * 50.0, member="segment plate",
                        loc=f"segment plate glue ({'+y' if sy > 0 else '-y'})", cap_t=plate_cap, cap_c=plate_cap,
                        mode_t="segment-to-heel glue shear", mode_c="segment-to-heel glue shear", group="leaf")
            m.support(f"ROLL{sy:+d}", cn, (0, 0, 1), mode="compression", member="rolling contact",
                      loc=f"segment on track ({'+y' if sy > 0 else '-y'})", cap_t=0, cap_c=tooth_cap * 4,
                      mode_c="tooth bearing on the track")
            m.support(f"TOOTH{sy:+d}", cn, (1, 0, 0), member="teeth", loc="segment / rack teeth (horizontal)",
                      cap_t=tooth_cap, cap_c=tooth_cap, mode_t="PLA tooth root shear", mode_c="PLA tooth root shear")
            m.support(f"SEATB{sy:+d}", g.bot_names[-1], (0, 0, 1), mode="compression", member="seat", loc="seat B",
                      cap_t=0, cap_c=seat_cap, mode_c="chord crushing across the grain at the seat")
        m.truss("CTy+", "CT+1", gL.top_names[0], 2000.0, member="link", nocheck=True)
        m.truss("CTy-", "CT-1", gR.top_names[0], 2000.0, member="link", nocheck=True)
        m.support("FLGy", "CT+1", (0, 1, 0), member="rack side", nocheck=True)
        # ---- ballast box on a pin through both segments
        self.add(skewer_piece("cw_pin", "", (CW_PIN[0], -(OUT + 6.0), CW_PIN[1]), (CW_PIN[0], OUT + 6.0, CW_PIN[1]),
                              desc="Ballast pin", category="counterweight", group="leaf", step=5))
        cw_ballast(self, "cw", T_translate(CW_PIN[0], 0, CW_PIN[1] - 20.0), N_CW, "leaf", lx=30, ly=24, lz=24)
        w_cw = (N_CW * M.NUT_M10_G + 7.0) * M.G
        self.extra_dead[gL.top_names[0]] = w_cw / 2
        self.extra_dead[gR.top_names[0]] = w_cw / 2
        # ---- winch on a pedestal, bridle from the two segment-centre stubs
        z_base = DRUM[1] - 22.0
        pedestal(self, "winch_ped", DRUM[0], side="A", lip=False, top=z_base, step=4)
        winch(self, "winch", DRUM[0], 0.0, z_base, step=4)
        for sy in (-1, 1):
            self.add(skewer_piece(f"centre_stub{sy:+d}", "", (XC, sy * (OUT + 1.0), ZC), (XC, sy * (OUT + 9.0), ZC),
                                  desc="Segment centre stub (line anchor)", category="mechanism", group="leaf", step=4))
            self.dyn_string(f"line{sy:+d}", ("leaf", (XC - 1.5, sy * (OUT + 8.0), ZC)),
                            ("fixed", (DRUM[0] + 3.0, sy * 9.0, DRUM[1] + DRUM_R)),
                            desc="Winch bridle line (segment centre to drum)", allowance=150.0)
        bolt_lock(self, "nose_lock", x_leaf=262.0 - 10.0, x_fixed=262.0 + 2.0, y=OUT + 5.0, z_bore=-25.0,
                  leaf_group="leaf", base_z=SEAT_Z)
        line_load(self, [gL, gR])
        plank_check(self)
        self.mech = Mechanism(crank_r=30.0, friction=0.15, note="Winch line on the ballast box")
        self.section_x2 = XC - 30.0

    def pose(self, group, s):
        if group == "leaf":
            th = OPEN * s
            return T_translate(-R * np.radians(th), 0, 0) @ T_rot("y", -th, about=(XC, 0, ZC))
        return np.eye(4)

    def _len(self, s):
        A, B = self._dyn_ends("dyn:line+1", s)
        return float(np.linalg.norm(B - A))

    def input_angle(self, s):
        return np.degrees((self._len(0.0) - self._len(s)) / DRUM_R)
