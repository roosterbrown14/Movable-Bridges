"""D07 - Folding articulated bridge (three-segment Z-fold).

Three short deck-truss segments joined by two hinges fold like a carpenter's
rule onto the land.  Joint 1-2 has its hinge at deck level (decks fold face to
face) plus a bottom latch that carries the chord tension when closed.  Joint
2-3 has its hinge at chord-bottom level (bottoms fold together) plus bearing
pads that carry the top-chord compression.  Two strings over a mast lift the
first and third segments; gravity folds the middle one.
"""
import numpy as np

from bridgelib import materials as M
from bridgelib.bridge import BridgeDesign, Mechanism
from bridgelib.geometry import T_translate, T_rot, pla_part, skewer_piece, string_piece
from bridgelib.rig import (abutments, pedestal, leaf_trusses, line_load, plank_check, bolt_lock, tower, winch,
                           pin_capacity, ABUT_TOP, GAP, SEAT_Z)
from bridgelib.truss import TrussSpec, OUT, Y_C

XA, ZA = -10.0, -40.0          # hinge A (seg1 bottom-left corner)
J12 = (92.0, 12.0)             # deck-level hinge between seg1 and seg2
J23 = (184.0, -40.0)           # chord-bottom hinge between seg2 and seg3
E = (90.0, 268.0, 92.0)        # segment angles at full fold (deg, CCW from +x); seg2 folds +178 deg about the deck hinge
MAST_X = -205.0
MAST_TOP = 205.0
DRUM_R = 8.0


def _ry(deg, about):
    return T_rot("y", -deg, about=(about[0], 0.0, about[1]))


class Design(BridgeDesign):
    id = 7
    slug = "07-folding-articulated"
    title = "Folding articulated bridge"
    tagline = "Three hinged segments fold up like a carpenter's rule onto the land (Z-fold)."
    concept = (
        "The span is split into three short deck-truss segments (102, 92 and 78 mm) joined by two hinges. Opening "
        "folds them into a Z standing on abutment A, so the whole channel is clear and the folded bridge is only "
        "about 160 mm tall. The engineering problem is that a hinge cannot carry bending, so each joint must "
        "**lock** when the bridge is closed:\n\n"
        "* **Joint 1-2:** hinge pins at **deck level** (the decks fold face to face). When closed, the top-chord compression "
        "passes through the pins, and a **latch** across the bottom chords carries the tension.\n"
        "* **Joint 2-3:** hinge pins at **chord-bottom level** (the bottoms fold together). The pins carry the bottom-chord "
        "tension, and printed **bearing pads** on the top chords carry the compression by contact.\n\n"
        "The joints are the weak links. The analysis checks the pins and the latch directly.")
    mechanism_text = (
        "* Segment 1 turns on stub pins at hinge A on printed bearing blocks.\n"
        "* A lattice **mast** behind the abutment carries two pulleys. String S1 runs to the tip of segment 1 and "
        "string S3 to the tip of segment 3, each on its own ratchet winch at the mast foot.\n"
        "* Hauling S1 lifts segment 1. Segment 2 hangs from the deck-level hinge, and hauling S3 folds segment 3 "
        "back up against it. Folded angles are 90 / 268 / 92 deg, so the faces diverge slightly and never jam.")
    operation_text = (
        "1. Pull the nose bolt at B and flip up both bottom latches at joint 1-2.\n"
        "2. Haul S1 and S3 together, keeping segment 2 hanging roughly vertical; the pawls hold each string.\n"
        "3. To close, pay out S3 first until segment 3 is horizontal, then S1. Check that the joint 2-3 pads meet, "
        "then drop the joint 1-2 latches and push in the nose bolt.")
    lock_text = ("Two **joint latches** (printed levers on segment 2 hooking skewer pins on segment 1) are structural: "
                 "they carry the bottom-chord tension at joint 1-2. The **nose bolt** at B holds segment 3 down.")
    automation_text = ("Optional but awkward: two steppers (one per string) and careful sequencing. The firmware profile "
                       "`BRIDGE_ID 7` drives both winches with a programmable lag. Manual operation is recommended.")
    assumptions = [
        "The fold sequence follows the scheduled angles (segment 1 up 90 deg, segment 2 +178 deg relative to it about the deck hinge, "
        "segment 3 -176 deg relative about the bottom hinge). In practice, gravity and the two strings set segment 2's angle.",
        "Hinge pins: single-shear 3 mm skewer stubs (106 N each). Latch: limited by the same pin (hook bending capacity is higher).",
        "Bearing pads at joint 2-3 are in full contact when closed (adjust with a drop of glue if there is a gap).",
    ]
    motion_joints = 7
    complexity_extra = 4

    # ------------------------------------------------------------------ kinematics
    def _T(self, s):
        e1, e2, e3 = (a * s for a in E)
        T1 = _ry(e1, (XA, ZA))
        j12 = T1 @ np.array([J12[0], 0, J12[1], 1.0])
        T2 = T_translate(j12[0] - J12[0], 0, j12[2] - J12[1]) @ _ry(e2, J12)
        j23 = T2 @ np.array([J23[0], 0, J23[1], 1.0])
        T3 = T_translate(j23[0] - J23[0], 0, j23[2] - J23[1]) @ _ry(e3, J23)
        return T1, T2, T3

    def pose(self, group, s):
        if group in ("seg1", "seg2", "seg3"):
            return self._T(s)[int(group[-1]) - 1]
        return np.eye(4)

    # ------------------------------------------------------------------ build
    def build(self):
        self.groups = ["fixed", "seg1", "seg2", "seg3"]
        abutments(self, land_a=280, land_b=150, width=240)
        s1 = TrussSpec(x0=XA, x1=92.0, n_panels=2, posts="both", top_ext=(4.0, -0.5), post_dx=(0.0, -1.0))
        s2 = TrussSpec(x0=92.0, x1=183.0, n_panels=2, posts="both", top_ext=(-0.5, -0.5), post_dx=(1.0, 1.0))
        s3 = TrussSpec(x0=185.0, x1=262.0, n_panels=2, posts="both", top_ext=(-0.5, 6.0), post_dx=(-1.0, 0.0))
        g1 = leaf_trusses(self, "S1", s1, "seg1", step=1, label="segment 1")
        g2 = leaf_trusses(self, "S2", s2, "seg2", step=1, label="segment 2", bracing="over")
        g3 = leaf_trusses(self, "S3", s3, "seg3", step=1, label="segment 3", seat_bottom=(-1,), bracing="over")
        self.template_prefixes = ["S1R", "S2R", "S3R"]
        m = self.model
        pin_cap, pin_mode = pin_capacity(t_boss=6.0, t_block=6.0)
        pedestal(self, "ped_B", GAP + 12.0, side="B", step=5)
        seat_cap = M.WOOD_FC_PERP * 4.0 * 20.0

        for side, (a, b, c) in ((-1, (g1[0], g2[0], g3[0])), (1, (g1[1], g2[1], g3[1]))):
            lab = "+y" if side > 0 else "-y"
            # hinge A: support at seg1 bottom-left node
            m.support(f"HAz{side:+d}", a.bot_names[0], (0, 0, 1), member="hinge A", loc=f"hinge A pin ({lab})",
                      cap_t=pin_cap, cap_c=pin_cap, mode_t=pin_mode, mode_c=pin_mode)
            m.support(f"HAx{side:+d}", a.bot_names[0], (1, 0, 0), member="hinge A", loc=f"hinge A pin ({lab}, horizontal)",
                      cap_t=pin_cap, cap_c=pin_cap, mode_t=pin_mode, mode_c=pin_mode)
            # joint 1-2: merge the top nodes (deck-level pin), latch the bottoms
            keep, drop = a.top_names[-1], b.top_names[0]
            m.merge(keep, drop)
            self.node_checks.append(dict(node=keep, elems=[e.name for e in m.elems if (e.i == m.node(keep) or e.j == m.node(keep))
                                                           and (a.p in e.name)], cap=pin_cap, member="hinge pin",
                                         loc=f"joint 1-2 deck-level hinge pin ({lab})", mode=pin_mode))
            m.truss(f"LATCH{side:+d}", a.bot_names[-1], b.bot_names[0], M.PLA.E * 30.0, member="joint latch",
                    loc=f"joint 1-2 bottom latch ({lab})", cap_t=pin_cap, cap_c=seat_cap * 2,
                    mode_t="latch pin shear (bottom-chord tension)", mode_c="chord end bearing", group="seg2")
            # joint 2-3: merge the bottom nodes (bottom pin), pads on top
            keep, drop = b.bot_names[-1], c.bot_names[0]
            m.merge(keep, drop)
            self.node_checks.append(dict(node=keep, elems=[e.name for e in m.elems if (e.i == m.node(keep) or e.j == m.node(keep))
                                                           and (b.p in e.name)], cap=pin_cap, member="hinge pin",
                                         loc=f"joint 2-3 bottom hinge pin ({lab})", mode=pin_mode))
            m.truss(f"PAD{side:+d}", b.top_names[-1], c.top_names[0], M.PLA.E * 40.0, mode="compression",
                    member="bearing pad", loc=f"joint 2-3 top bearing pads ({lab})", cap_t=0,
                    cap_c=M.PLA_BEARING * 7.5 * 10.0, mode_c="PLA pad bearing", group="seg3")
            m.support(f"SEATB{side:+d}", c.bot_names[-1], (0, 0, 1), mode="compression", member="seat", loc="seat B",
                      cap_t=0, cap_c=seat_cap, mode_c="chord crushing across the grain at the seat")
        m.support("HAy", g1[1].bot_names[0], (0, 1, 0), member="hinge A", nocheck=True)

        # ---------------- hinge hardware (CAD)
        for side in (-1, 1):
            rz = T_rot("z", 180) if side < 0 else np.eye(4)
            def mir(T):
                return T @ rz
            # hinge A: knuckle on seg1, bearing block on the abutment, stub pin
            mir = np.eye(4) if side > 0 else T_rot("x", 180)       # mirror about the x-z plane
            k = self.add(pla_part(f"kA{side:+d}", "", "hinge_knuckle", T_translate(XA, side * OUT, ZA) @ mir,
                                  desc="Hinge knuckle (plate)", L=20.0, H=10.0, t=2.5, side=-1, plate_dz=5.0 * side))
            k.category, k.group, k.step, k.glue_area = "mechanism", "seg1", 3, 200.0
            bb = self.add(pla_part(f"bA{side:+d}", "", "bearing_block", T_translate(XA, side * 42.0, ABUT_TOP),
                                   desc="Hinge A bearing block", h_axis=ZA - ABUT_TOP, w=10.0, t=8.0, base_l=20.0))
            bb.category, bb.step = "support", 5
            self.add(skewer_piece(f"pinA{side:+d}", "", (XA, side * (OUT + 1.0), ZA), (XA, side * 49.0, ZA),
                                  desc="Hinge pin (skewer stub)", category="mechanism", step=5))
            for (jx, jz, ga, gb, grp_pin, dz) in ((J12[0], J12[1], "seg1", "seg2", "seg1", -5.0),
                                                  (J23[0], J23[1], "seg2", "seg3", "seg2", 5.0)):
                ki = self.add(pla_part(f"ki{jx:.0f}{side:+d}", "", "hinge_knuckle", T_translate(jx, side * OUT, jz) @ mir,
                                       desc="Hinge knuckle (plate)", L=20.0, H=10.0, t=2.5, side=1, plate_dz=dz * side))
                ki.category, ki.group, ki.step, ki.glue_area = "mechanism", ga, 3, 200.0
                ko = self.add(pla_part(f"ko{jx:.0f}{side:+d}", "", "hinge_knuckle2", T_translate(jx, side * OUT, jz) @ mir,
                                       desc="Hinge knuckle (outer, offset)", L=20.0, H=10.0, t=2.5, offset=8.7, plate_dz=dz * side))
                ko.category, ko.group, ko.step, ko.glue_area = "mechanism", gb, 3, 200.0
                self.add(skewer_piece(f"pin{jx:.0f}{side:+d}", "", (jx, side * (OUT + 1.0), jz), (jx, side * (OUT + 16.0), jz),
                                      desc="Hinge pin (skewer stub)", category="mechanism", group=grp_pin, step=3))
            # joint 1-2 bottom latch: pin lug on seg1, lever + pivot lug on seg2
            l1 = self.add(pla_part(f"latchlug1{side:+d}", "", "lug", T_translate(84.0, side * OUT, -36.5) @ mir,
                                   desc="Latch pin lug (on segment 1)", L=12, H=12, t=3.0, boss_l=6.0))
            l1.category, l1.group, l1.step, l1.glue_area = "lock", "seg1", 6, 140.0
            l2 = self.add(pla_part(f"latchlug2{side:+d}", "", "lug", T_translate(102.0, side * OUT, -30.0) @ mir,
                                   desc="Latch pivot lug (on segment 2)", L=12, H=12, t=3.0, boss_l=6.0))
            l2.category, l2.group, l2.step, l2.glue_area = "lock", "seg2", 6, 140.0
            for xx, zz, grp in ((84.0, -36.5, "seg1"), (102.0, -30.0, "seg2")):
                self.add(skewer_piece(f"latchpin{xx:.0f}{side:+d}", "", (xx, side * (OUT + 1.0), zz), (xx, side * (OUT + 14.5), zz),
                                      desc="Latch pin (skewer stub)", category="lock", group=grp, step=6))
            lv = self.add(pla_part(f"latch{side:+d}", "", "latch_lever",
                                   T_translate(102.0, side * (OUT + 11.5), -30.0) @ T_rot("z", 180),
                                   desc="Joint latch lever", L=24.0, w=6.0, t=4.0, hook=8.0))
            lv.category, lv.group, lv.step = "lock", "seg2", 6
            # joint 2-3 bearing pads (top chords)
            for xx, grp in ((J23[0] - 1.5 - 3.75, "seg2"), (J23[0] - 1.5 + 3.75 + 3.0, "seg3")):
                pd = self.add(pla_part(f"pad{xx:.0f}{side:+d}", "", "bearing_pad", T_translate(xx, side * (OUT + 6.0), 5.0),
                                       desc="Joint bearing pad", lx=7.5, ly=12.0, lz=10.0))
                pd.category, pd.group, pd.step, pd.glue_area = "mechanism", grp, 3, 100.0

        # ---------------- mast, pulleys, strings, winches
        ztop, zax = tower(self, "mast", MAST_X, 0.0, ABUT_TOP, MAST_TOP - ABUT_TOP, step=5)
        self.add(skewer_piece("mast_axle", "", (MAST_X, -24.0, zax), (MAST_X, 24.0, zax), desc="Mast pulley axle",
                              category="mechanism", step=5))
        for y, nm in ((15.0, "S1"), (-15.0, "S3")):
            pu = self.add(pla_part(f"mast_pulley_{nm}", "", "pulley", T_translate(MAST_X, y, zax), desc="Pulley 20 mm"))
            pu.category, pu.step = "mechanism", 5
        self.dyn_string("S1", ("seg1", (J12[0], OUT + 15.5, J12[1])), ("fixed", (MAST_X + 10.0, 15.0, zax)),
                        desc="Lift string S1 (tied to the joint 1-2 hinge pin, +y)")
        self.dyn_string("S3", ("seg3", (255.0, -15.0, 12.5)), ("fixed", (MAST_X + 10.0, -15.0, zax)), desc="Lift string S3 (segment 3)")
        for y, nm in ((42.0, "S1"), (-42.0, "S3")):
            winch(self, f"winch_{nm}", MAST_X - 45.0, y, ABUT_TOP, step=4, rot_z=0 if y > 0 else 180)
            self.add(string_piece(f"{nm}_down", "", [(MAST_X - 10.0, y / 2.1, zax), (MAST_X - 45.0, y, ABUT_TOP + 30.0)],
                                  desc=f"String {nm} (mast to winch)", category="mechanism", step=6, tie_allow=120))
        for nm, grp, xx, yy in (("S3", "seg3", 255.0, -15.0),):
            cl = self.add(pla_part(f"cleat_{nm}", "", "cleat", T_translate(xx, yy, 12.0), desc="String cleat"))
            cl.category, cl.group, cl.step, cl.glue_area = "mechanism", grp, 6, 80.0
        bolt_lock(self, "nose_lock", x_leaf=262.0 - 10.0, x_fixed=262.0 + 2.0, y=OUT + 5.0, z_bore=-25.0,
                  leaf_group="seg3", base_z=SEAT_Z)
        line_load(self, [g1[0], g1[1], g2[0], g2[1], g3[0], g3[1]])
        plank_check(self)
        self.mech = Mechanism(crank_r=30.0, friction=0.25, note="Work of both strings referred to winch S1")
        self.section_x2 = J12[0] - 6

    def _len(self, s):
        A, B = self._dyn_ends("dyn:S1", s)
        return float(np.linalg.norm(B - A))

    def input_angle(self, s):
        return np.degrees((self._len(0.0) - self._len(s)) / DRUM_R)
