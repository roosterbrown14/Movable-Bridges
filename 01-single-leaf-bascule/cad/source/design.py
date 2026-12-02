"""D01 - Single-leaf trunnion bascule (gear-quadrant drive).

One rigid deck-truss leaf pivots on two stub trunnions at abutment A.  A PLA
gear sector glued to the +y trunnion hub meshes with a 12-tooth pinion turned
by a hand crank (3.33 : 1).  A ratchet pawl on the pinion holds the leaf open;
a nose latch at abutment B holds it down when closed.
"""
import numpy as np

from bridgelib import materials as M
from bridgelib.bridge import BridgeDesign, Mechanism
from bridgelib.geometry import T_translate, T_rot, pla_part, skewer_piece
from bridgelib.rig import (abutments, pedestal, leaf_trusses, line_load, plank_check, pin_capacity,
                           bolt_lock, ABUT_TOP, GAP, SEAT_Z)
from bridgelib.truss import TrussSpec, OUT

X0, X1, NP = -54.0, 262.0, 7
XT, ZT = X0 + (X1 - X0) / NP, -15.0   # trunnion axis on top node 1
OPEN_DEG = 82.0
SECTOR_T, PINION_T = 40, 12
MOD = 1.5


class Design(BridgeDesign):
    id = 1
    slug = "01-single-leaf-bascule"
    title = "Single-leaf trunnion bascule"
    tagline = "One rigid leaf rotates 82 deg about stub trunnions; gear-sector and crank drive."
    concept = (
        "A single 330 mm Warren deck-truss leaf spans the whole gap. At abutment A it hangs on two "
        "3 mm skewer **stub trunnions** that run in printed bearing towers; at abutment B the nose rests "
        "on a printed seat. Opening rotates the leaf 82 deg about the trunnion so the whole channel "
        "is clear. This is the classic fixed-trunnion (\"Chicago\") bascule without a counterweight: "
        "the leaf weighs well under 100 g, so the crank force stays around 1-2 N without one.")
    mechanism_text = (
        "* A 40-tooth (module 1.5) **gear sector** is glued over the +y trunnion hub plate and turns with the leaf.\n"
        "* A 12-tooth **pinion** on a skewer shaft meshes with it from behind; a separate **crank** (30 mm radius) "
        "on the outer end of the shaft turns the pinion. Ratio 40/12 = 3.33, so 273 deg of crank rotation opens the leaf 82 deg.\n"
        "* A **ratchet pawl** drops into the pinion teeth and stops the leaf falling back. Lift the pawl to lower the leaf.")
    operation_text = (
        "1. Flip the nose latch at abutment B up.\n2. Turn the crank (about 3/4 turn). The pawl clicks over the pinion teeth.\n"
        "3. To close: hold the crank, lift the pawl, and let the leaf down under control until it sits on the seat.\n4. Drop the nose latch.")
    lock_text = ("**Nose latch** (printed lever on the leaf tip that hooks a keeper on pedestal B) stops the leaf bouncing "
                 "or lifting under off-centre loads. **Ratchet pawl** holds it open.")
    automation_text = ("Optional: a 28BYJ-48 stepper can replace the crank but needs an extra 3:1 spur reduction "
                       "(see the torque chart). Firmware profile `BRIDGE_ID 1`.")
    motion_joints = 3          # trunnion, pinion shaft, pawl
    complexity_extra = 1       # one gear mesh

    def build(self):
        self.groups = ["fixed", "leaf"]
        abutments(self, land_a=180, land_b=120, pit_a=(60.0, 31.0))
        spec = TrussSpec(x0=X0, x1=X1, n_panels=NP, depth=50.0, posts="right", top_ext=(4.0, 6.0), sway_every=2)
        gL, gR = leaf_trusses(self, "LF", spec, "leaf", step=1, label="leaf", seat_bottom=(-1,))
        self.girders = (gL, gR)
        pedestal(self, "ped_B", X1, side="B", step=5)
        m = self.model

        # ---- trunnion hubs, stub axles, bearing towers
        pin_cap, pin_mode = pin_capacity(t_boss=9.0, t_block=8.0)
        for side, g in ((-1, gL), (1, gR)):
            T = T_translate(XT, side * OUT, ZT) @ (T_rot("z", 180) if side < 0 else np.eye(4))
            h = self.add(pla_part(f"hub_{side:+d}", "", "hub_plate", T, desc="Trunnion hub plate",
                                  L=34.0, H=40.0, t=3.0, boss_d=11.0, boss_l=6.0 if side < 0 else 0.0))
            h.category, h.group, h.step, h.glue_area = "mechanism", "leaf", 3, 300.0
            self.add(skewer_piece(f"trunnion_{side:+d}", "", (XT, side * (OUT + 1.0), ZT), (XT, side * 49.0, ZT),
                                  desc="Trunnion stub axle", category="mechanism", group="leaf", step=3))
            tw = self.add(pla_part(f"tower_{side:+d}", "", "bearing_block",
                                   T_translate(XT, side * 42.0, ABUT_TOP), desc="Trunnion bearing tower",
                                   h_axis=ZT - ABUT_TOP, w=10.0, t=8.0, base_l=26.0))
            tw.category, tw.step = "support", 5
            # analysis: trunnion node + hub links + supports
            tn = m.node(f"TRN{side:+d}", (XT, side * 24.5, ZT))
            hub_cap = M.GLUE.fv * 300.0
            for nd in (g.top_names[1], g.bot_names[0], g.bot_names[1]):
                m.truss(f"HUB{side:+d}{nd}", tn, nd, M.PLA.E * 60.0, member="trunnion hub",
                        loc=f"trunnion hub plate ({'+y' if side > 0 else '-y'})",
                        cap_t=hub_cap, cap_c=hub_cap, mode_t="hub plate glue shear", mode_c="hub plate glue shear",
                        group="leaf")
            m.support(f"TRz{side:+d}", tn, (0, 0, 1), member="trunnion", loc=f"trunnion stub ({'+y' if side > 0 else '-y'})",
                      cap_t=pin_cap, cap_c=pin_cap, mode_t=pin_mode, mode_c=pin_mode)
            m.support(f"TRx{side:+d}", tn, (1, 0, 0), member="trunnion", loc="trunnion stub (horizontal)",
                      cap_t=pin_cap, cap_c=pin_cap, mode_t=pin_mode, mode_c=pin_mode)
            seat_cap = M.WOOD_FC_PERP * 4.0 * 20.0
            m.support(f"SEAT{side:+d}", g.bot_names[-1], (0, 0, 1), mode="compression", member="seat",
                      loc="nose seat on pedestal B", cap_t=0, cap_c=seat_cap,
                      mode_c="chord crushing across the grain at the seat")
        # hub plates are stiff out of the girder plane: tie each trunnion node across to the other girder
        m.truss("HUBy+", "TRN+1", gL.top_names[1], M.PLA.E * 20.0, member="hub (out-of-plane)", nocheck=True, group="leaf")
        m.truss("HUBy-", "TRN-1", gR.top_names[1], M.PLA.E * 20.0, member="hub (out-of-plane)", nocheck=True, group="leaf")
        m.support("TRy", "TRN+1", (0, 1, 0), member="trunnion", nocheck=True)

        # ---- gear sector (+y side), pinion, crank, pawl
        ys = OUT + 3.0 + 2.5                       # sector mid-plane, on the hub plate
        sec = self.add(pla_part("sector", "", "sector_gear", T_translate(XT, ys, ZT), desc="Gear sector 40T m1.5 (95 deg)",
                                module=MOD, teeth_full=SECTOR_T, angle_deg=95.0, thick=5.0, start_deg=95.0))
        sec.category, sec.group, sec.step, sec.glue_area = "mechanism", "leaf", 3, 150.0
        cd = MOD * (SECTOR_T + PINION_T) / 2
        xp = XT - cd
        self.pinion_xz = (xp, ZT)
        pin = self.add(pla_part("pinion", "", "spur_gear", T_translate(xp, ys, ZT) @ T_rot("y", 15),
                                desc="Pinion 12T m1.5", module=MOD, teeth=PINION_T, thick=5.0, bore=3.1))
        pin.category, pin.step, pin.group = "mechanism", 4, "pinion"
        self.add(skewer_piece("pinion_shaft", "", (xp, ys - 2.4, ZT), (xp, 64.0, ZT), desc="Pinion shaft",
                              category="mechanism", step=4, group="pinion"))
        bb = self.add(pla_part("pinion_block", "", "bearing_block", T_translate(xp, 42.0, ABUT_TOP),
                               desc="Pinion bearing tower", h_axis=ZT - ABUT_TOP, w=10.0, t=8.0, base_l=26.0))
        bb.category, bb.step = "mechanism", 4
        cr = self.add(pla_part("crank", "", "crank", T_translate(xp, 47.0, ZT), desc="Crank 30 mm", r=30.0))
        cr.category, cr.step, cr.group = "mechanism", 4, "pinion"
        xpw = xp - 26.0
        pb = self.add(pla_part("pawl_post", "", "bearing_block", T_translate(xpw, ys - 5.0, ABUT_TOP),
                               desc="Pawl post", h_axis=ZT - ABUT_TOP + 14.0, w=8.0, t=5.0, base_l=20.0))
        pb.category, pb.step = "mechanism", 4
        pw = self.add(pla_part("pawl", "", "pawl", T_translate(xpw, ys, ZT + 14.0) @ T_rot("y", 28),
                               desc="Ratchet pawl"))
        pw.category, pw.step = "mechanism", 4
        self.add(skewer_piece("pawl_pin", "", (xpw, ys - 8.0, ZT + 14.0), (xpw, ys + 3.0, ZT + 14.0),
                              desc="Pawl pivot pin", category="mechanism", step=4))

        # ---- nose lock: sliding skewer bolt through a guide on the leaf and one on pedestal B
        bolt_lock(self, "nose_lock", x_leaf=X1 - 10.0, x_fixed=X1 + 2.0, y=OUT + 5.0, z_bore=-25.0,
                  leaf_group="leaf", base_z=SEAT_Z)

        line_load(self, [gL, gR])
        plank_check(self)
        self.mech = Mechanism(crank_r=30.0, friction=0.15,
                              note="Gear sector 40T / pinion 12T, crank on pinion shaft")

    def pose(self, group, s):
        if group == "leaf":
            return T_rot("y", -OPEN_DEG * s, about=(XT, 0, ZT))
        if group == "pinion":
            ang = OPEN_DEG * s * SECTOR_T / PINION_T
            return T_rot("y", ang, about=(self.pinion_xz[0], 0, self.pinion_xz[1]))
        return np.eye(4)

    def input_angle(self, s):
        return OPEN_DEG * s * SECTOR_T / PINION_T
