"""D09 - Tilting ("eyelid") bridge, Gateshead type.

A deck that is curved in plan and an arch are joined by string hangers and
fixed to two end hubs that turn on a common axis along the bridge (x).  Tilting
the whole frame 45 deg about that axis raises the curved deck like an eyelid,
and the arch tips over to the other side.  Deck: a box-beam spine of craft
sticks in six straight segments joined by printed collars.  Arch: 3-ply
laminated sticks.  Drive: a gear sector on hub A and a crank pinion.
"""
import numpy as np

from bridgelib import materials as M
from bridgelib.bridge import BridgeDesign, Mechanism
from bridgelib.geometry import (Part, Box, T_translate, T_rot, pla_part, skewer_piece, string_piece, apply)
from bridgelib.rig import (abutments, pedestal, plank_check, pin_capacity, ABUT_TOP, GAP)

XA, XB = -14.0, GAP + 14.0     # hub axle points (on the tilt axis y = 0, z = 0)
SAG = 100.0                    # deck sagitta in plan (toward -y), circular arc
ZAP = 150.0                    # arch apex height (closed)
TILT = 45.0
NSEG = 7
SPW, SPH = 24.0, 28.0          # spine box outer size
SOCK = 8.0                     # spine socket depth inside the hub
SEC_T, PIN_T, MOD = 40, 12, 1.5
YPIN = MOD * (SEC_T + PIN_T) / 2


def _arc_nodes(p0, p1, sag, n):
    """n+1 points at equal angle on a circular arc (in plan) from p0 to p1 bulging by sag toward -y."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    a = np.linalg.norm(p1 - p0) / 2
    R = (a * a + sag * sag) / (2 * sag)
    mid = (p0 + p1) / 2
    c = mid + np.array([0, R - sag, 0])                    # centre on the +y side
    a0 = np.arctan2(p0[1] - c[1], p0[0] - c[0])
    a1 = np.arctan2(p1[1] - c[1], p1[0] - c[0])
    if a1 < a0:                     # take the minor arc through -90 deg (the -y side)
        a1 += 2 * np.pi
    t = np.linspace(a0, a1, n + 1)
    return np.c_[c[0] + R * np.cos(t), c[1] + R * np.sin(t), np.full(n + 1, p0[2])]


def _parabola_nodes(p0, p1, sag, n, axis="y"):
    """n+1 points at equal arc length on a parabola from p0 to p1 bulging by sag
    (in -y for the deck, +z for the arch)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    t = np.linspace(0, 1, 2001)
    base = p0[None, :] + t[:, None] * (p1 - p0)[None, :]
    bulge = 4 * sag * t * (1 - t)
    if axis == "y":
        base[:, 1] -= bulge
    else:
        base[:, 2] += bulge
    seg = np.linalg.norm(np.diff(base, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    targets = np.linspace(0, s[-1], n + 1)
    idx = [int(np.argmin(np.abs(s - tt))) for tt in targets]
    return base[idx]


class Design(BridgeDesign):
    id = 9
    slug = "09-tilting"
    title = "Tilting bridge (eyelid)"
    tagline = "A plan-curved deck and its arch tilt 45 deg together about the bridge axis, like an eyelid."
    concept = (
        "Modelled on the Gateshead Millennium Bridge. The deck is **curved in plan** (circular arc, 100 mm sagitta), with a vertical arch "
        "above the straight line between the two hubs. Five string hangers tie the deck to the arch. Deck and arch both "
        "fix into two printed end hubs that turn on skewer stub axles along the bridge's own axis. Tilting the "
        "whole frame 45 deg about that axis lifts the deck crown about 70 mm above the bearing level at the "
        "crown, while the arch tips down to 45 deg on the other side. The boat passes under both. "
        "Structurally it is the only design that works in three dimensions: the deck carries load by bending and "
        "**torsion**, the hangers pull it towards the arch, and the hubs and axle stubs collect everything.")
    mechanism_text = (
        "* **Spine:** a 24 x 28 mm box beam of craft sticks (2-ply flanges, stacked-stick webs) in seven straight segments joined by "
        "printed **collars** at the kinks. 57 mm deck planks run square across the spine.\n"
        "* **Arch:** 3 plies x 2 sticks deep (6 x 20 mm) of laminated craft sticks in seven segments with printed collars.\n"
        "* **Drive:** a 40-tooth gear sector glued to hub A's outer face meshes with a 12-tooth pinion on a crank shaft (3.33:1), "
        "so 150 deg of crank tilts the frame 45 deg. A ratchet pawl on the pinion holds it.")
    operation_text = ("1. Lift the closed-position stop pawl.\n2. Turn the crank about 150 deg; the deck rises and the arch lowers.\n"
                      "3. Reverse to close until the deck sits on its stop.")
    lock_text = ("The gear train, with a ratchet on the pinion, holds any angle. At the closed position both hubs bear on "
                 "printed stops on their pedestals, which share the torsional reaction of an off-axis deck load.")
    automation_text = ("Optional: 28BYJ-48 on the pinion shaft. The peak is about 24 N mm at the crank (the unbalanced deck "
                       "needs about 80 N mm at the hub), which is at the limit of direct drive, so the firmware profile `BRIDGE_ID 9` "
                       "assumes an extra printed 3:1 reduction for margin.")
    assumptions = [
        "Collars make the spine and arch continuous at the kinks (they are glued sleeves 16 mm and 12 mm long).",
        "Hub axle stubs are single-shear 3 mm skewers (no inner bearing is possible because the channel side is open); they govern.",
        "The test load is applied at the deck crown node (the 80 mm loading block is shorter than one spine segment).",
        "The arch is checked for out-of-plane buckling over half its length (hangers give some lateral support).",
    ]
    motion_joints = 4
    complexity_extra = 2

    def build(self):
        self.groups = ["fixed", "deck", "pinion"]
        abutments(self, land_a=160, land_b=160, width=260)
        m = self.model
        # ---------------- geometry: deck spine nodes (iterate so the hub socket follows the first segment)
        a0 = np.radians(-70.0)
        for _ in range(4):
            n0 = np.array([XA + SOCK * np.cos(a0), SOCK * np.sin(a0), 0.0])
            n6 = np.array([XB - SOCK * np.cos(a0), SOCK * np.sin(a0), 0.0])
            N = _arc_nodes(n0, n6, SAG, NSEG)
            d = N[1] - N[0]
            a0 = np.arctan2(d[1], d[0])
        self.spine = N
        self.alpha0 = np.degrees(a0)
        # arch nodes
        foot_z = SPH / 2 + 3 + 12.0
        f0 = np.array([XA + 13.0, 0, foot_z])
        f6 = np.array([XB - 13.0, 0, foot_z])
        F = _parabola_nodes(f0, f6, ZAP - foot_z, NSEG, "z")
        self.arch = F
        tilt0 = np.degrees(np.arctan2(F[1][0] - F[0][0], F[1][2] - F[0][2]))
        # ---------------- hubs, stubs, bearings, pedestals
        pin_cap, pin_mode = pin_capacity(t_boss=10.0, t_block=8.0)
        for end, xh, side in (("A", XA, 1), ("B", XB, -1)):
            hub = self.add(pla_part(f"hub_{end}", "", "tilt_hub2", T_translate(xh, 0, 0),
                                    desc="Tilt hub (axle, spine and arch sockets)",
                                    angle_deg=self.alpha0 if side > 0 else -self.alpha0, side=side, arch_tilt=tilt0,
                                    arch_t=20.0, foot_z=foot_z))
            hub.category, hub.group, hub.step, hub.glue_area = "mechanism", "deck", 3, 1500.0
            xb = xh - side * 12.0
            pedestal(self, f"ped_{end}", xb, side=end, lip=False, w=30.0, top=-25.0, step=5)
            bb = self.add(pla_part(f"bearing_{end}", "", "bearing_block", T_translate(xb, 0, -25.0) @ T_rot("z", 90),
                                   desc="Axle bearing block", h_axis=25.0, w=10.0, t=8.0, base_l=22.0))
            bb.category, bb.step = "support", 5
            self.add(skewer_piece(f"axle_{end}", "", (xh + side * 18.0, 0, 0), (xh - side * 20.0, 0, 0),
                                  desc="Hub axle stub (skewer)", category="mechanism", group="deck", step=5))
        # ---------------- spine segments (12 sticks each) + collars + planks
        P = M.STICK_T
        gap = 4.0
        for k in range(NSEG):
            a, b = N[k], N[k + 1]
            d = b - a
            L = float(np.linalg.norm(d))
            ang = np.degrees(np.arctan2(d[1], d[0]))
            s0 = (0.0 if k == 0 else gap)
            s1 = (0.0 if k == NSEG - 1 else gap)
            Lp = L - s0 - s1
            c = a + d / L * (s0 + Lp / 2)
            Tc = T_translate(*c) @ T_rot("z", ang)
            pieces = []
            for zf, sgn in ((SPH / 2, 1), (-SPH / 2, -1)):          # flanges: 2 plies x 2 sticks
                for ply in (0, 1):
                    z = sgn * (zf * sgn - P / 2 - ply * P)
                    for yy in (-5.0, 5.0):
                        pieces.append(("flange", Box(Lp, 10.0, P), (0, yy, z)))
            for yy in (-(SPW / 2 - P / 2), SPW / 2 - P / 2):          # webs: 2 sticks on edge, stacked
                for z in (-5.0, 5.0):
                    pieces.append(("web", Box(Lp, P, 10.0), (0, yy, z)))
            for j, (kind, spec, off) in enumerate(pieces):
                self.add(Part(f"spine{k}_{j}", "", "wood", spec, Tc @ T_translate(*off), desc=f"Spine {kind} stick",
                              category="spine", group="deck", step=1, cut_len=Lp, glue_area=Lp * 4))
            # planks across the spine, clear of the collars
            u = d / L
            nrm = np.array([-u[1], u[0], 0])
            t_lo = 13.0 if k > 0 else 22.0
            t_hi = L - (13.0 if k < NSEG - 1 else 22.0)
            pitch = 12.6
            npk = int((t_hi - t_lo) // pitch) + 1
            for j in range(npk):
                tpos = t_lo + j * pitch + 5.0
                if tpos > t_hi:
                    break
                pc = a + u * tpos + np.array([0, 0, SPH / 2 + P / 2])
                self.add(Part(f"plank{k}_{j}", "", "wood", Box(10.0, 57.0, P), T_translate(*pc) @ T_rot("z", ang),
                              desc="Deck plank (half stick)", category="deck", group="deck", step=2, cut_len=57.0,
                              glue_area=10 * 24))
            if k > 0:                                                # collar at node k
                dprev = N[k] - N[k - 1]
                bis = dprev / np.linalg.norm(dprev) + u
                angb = np.degrees(np.arctan2(bis[1], bis[0]))
                co = self.add(pla_part(f"spine_collar{k}", "", "collar", T_translate(*N[k]) @ T_rot("z", angb),
                                       desc="Spine collar (hanger eyelet)", w=SPW + 3.4, h=SPH, L=18.0, wall=2.4, eyelet="side"))
                co.category, co.group, co.step, co.glue_area = "mechanism", "deck", 3, 800.0
        # ---------------- arch segments (3 plies) + collars
        for k in range(NSEG):
            a, b = F[k], F[k + 1]
            d = b - a
            L = float(np.linalg.norm(d))
            ang = np.degrees(np.arctan2(d[2], d[0]))
            s0 = (-8.0 if k == 0 else 4.0)
            s1 = (-8.0 if k == NSEG - 1 else 4.0)
            Lp = L - s0 - s1
            c = a + d / L * (s0 + Lp / 2)
            for ply, yy in enumerate((-2.0, 0.0, 2.0)):
                for zz in (-5.0, 5.0):
                    self.add(Part(f"arch{k}_{ply}{int(zz > 0)}", "", "wood", Box(Lp, P, 10.0),
                                  T_translate(*c) @ T_rot("y", -ang) @ T_translate(0, yy, zz),
                                  desc="Arch ply stick", category="arch", group="deck", step=1, cut_len=Lp, glue_area=Lp * 10))
            if k > 0:
                dprev = F[k] - F[k - 1]
                bis = dprev / np.linalg.norm(dprev) + d / L
                angb = np.degrees(np.arctan2(bis[2], bis[0]))
                co = self.add(pla_part(f"arch_collar{k}", "", "collar", T_translate(*F[k]) @ T_rot("y", -angb),
                                       desc="Arch collar (hanger eyelet)", w=6.5, h=26.0, L=18.0, wall=2.0, eyelet="below"))
                co.category, co.group, co.step, co.glue_area = "mechanism", "deck", 3, 300.0
        # ---------------- hangers
        for k in range(1, NSEG):
            dprev = N[k] - N[k - 1]
            dnext = N[k + 1] - N[k]
            bis = dprev / np.linalg.norm(dprev) + dnext / np.linalg.norm(dnext)
            bis /= np.linalg.norm(bis)
            side_v = np.array([-bis[1], bis[0], 0.0])
            pa = N[k] + side_v * (SPW / 2 + 2.4 + 3.0)
            pb = F[k] - np.array([0, 0, 13.3 + 2.0 + 3.0])
            self.add(string_piece(f"hanger{k}", "", [pa, pb], desc="Hanger string", category="mechanism", step=6, group="deck"))
        # ---------------- drive: sector on hub A, pinion, crank, pinion pedestal
        sec = self.add(pla_part("sector", "", "sector_gear", T_translate(XA - 2.5, 0, 0) @ T_rot("z", 90),
                                desc="Gear sector 40T m1.5 (65 deg)", module=MOD, teeth_full=SEC_T, angle_deg=65.0,
                                thick=5.0, start_deg=-10.0))
        sec.category, sec.group, sec.step, sec.glue_area = "mechanism", "deck", 3, 300.0
        pedestal(self, "ped_pinion", XA - 12.0, side="A", lip=False, w=24.0, y=YPIN, top=-25.0, step=4)
        pb_ = self.add(pla_part("pinion_block", "", "bearing_block", T_translate(XA - 12.0, YPIN, -25.0) @ T_rot("z", 90),
                                desc="Pinion bearing block", h_axis=25.0, w=10.0, t=8.0, base_l=20.0))
        pb_.category, pb_.step = "mechanism", 4
        pn = self.add(pla_part("pinion", "", "spur_gear", T_translate(XA - 2.5, YPIN, 0) @ T_rot("z", 90) @ T_rot("y", 15),
                               desc="Pinion 12T m1.5", module=MOD, teeth=PIN_T, thick=5.0, bore=3.1))
        pn.category, pn.step, pn.group = "mechanism", 4, "pinion"
        self.add(skewer_piece("pinion_shaft", "", (XA + 0.5, YPIN, 0), (XA - 50.0, YPIN, 0), desc="Pinion shaft",
                              category="mechanism", step=4, group="pinion"))
        cr = self.add(pla_part("crank", "", "crank", T_translate(XA - 44.0, YPIN, 0) @ T_rot("z", 90), desc="Crank 30 mm", r=30.0))
        cr.category, cr.step, cr.group = "mechanism", 4, "pinion"

        # ---------------- analysis model
        Ef, G = M.WOOD.E, M.WOOD.E / 16
        A_s = 2 * (20 * 4) + 2 * (2 * 20)
        Iv = 2 * (80 * 12 ** 2) + 2 * (2 * 20 ** 3 / 12) + 2 * (20 * 4 ** 3 / 12)
        Il = 2 * (4 * 20 ** 3 / 12) + 2 * (20 * 2) * 11 ** 2
        Js = 4 * (22 * 24) ** 2 / (22 / 4 * 2 + 24 / 2 * 2)
        Qf = 80 * 12
        spine_cap = dict(A=A_s, Sy=Iv / 14, Sz=Il / 12, ft=M.WOOD.ft * 0.5, fc=M.WOOD.fc, fb=M.WOOD.fb * 0.5,
                         Vcap=M.GLUE.fv * 8 * Iv / Qf, Tcap=2 * (22 * 24) * M.GLUE.fv * 4)
        for k, p in enumerate(N):
            m.node(f"N{k}", p)
        for k in range(NSEG):
            m.beam(f"SP{k}", f"N{k}", f"N{k + 1}", Ef, A_s, Iv, Il, Js, G=G, ref=(0, 0, 1), member="deck spine",
                   loc=f"deck spine segment {k + 1}", beam=spine_cap, mode_b="box-beam bending / torsion (glue seams, splices)",
                   group="deck")
        A_a, Iout, Iin = 120.0, 20 * 6 ** 3 / 12, 6 * 20 ** 3 / 12
        arch_len = sum(np.linalg.norm(F[k + 1] - F[k]) for k in range(NSEG))
        arch_cap = dict(A=A_a, Sy=20 * 36 / 6, Sz=6 * 400 / 6, ft=M.WOOD.ft * 2 / 3, fc=M.WOOD.fc, fb=M.WOOD.fb * 2 / 3,
                        Pcr=np.pi ** 2 * Ef * Iout / (arch_len / 2) ** 2)
        for k, p in enumerate(F):
            m.node(f"F{k}", p)
        for k in range(NSEG):
            m.beam(f"AR{k}", f"F{k}", f"F{k + 1}", Ef, A_a, Iout, Iin, 180.0, G=G, ref=(0, 1, 0), member="arch",
                   loc=f"arch segment {k + 1}", beam=arch_cap, mode_b="arch bending + compression (out-of-plane buckling)",
                   group="deck")
        str_EA = M.STRING.E * np.pi * M.STRING_D ** 2 / 4
        for k in range(1, NSEG):
            m.truss(f"HG{k}", f"N{k}", f"F{k}", str_EA, mode="tension", member="hanger", loc=f"hanger {k}",
                    cap_t=M.STRING_CAP_N, cap_c=0, mode_t="knotted string tension", group="deck")
        for end, xh, ns, nf in (("A", XA, "N0", "F0"), ("B", XB, f"N{NSEG}", f"F{NSEG}")):
            h = m.node(f"H{end}", (xh, 0, 0))
            for nd in (ns, nf):
                m.beam(f"HUB{end}{nd}", h, nd, M.PLA.E, 600.0, 2e4, 2e4, 2e4, ref=(0, 0, 1) if nd == ns else (0, 1, 0),
                       member="hub", nocheck=True, group="deck")
            m.support(f"AXz{end}", h, (0, 0, 1), member="axle stub", loc=f"hub {end} axle stub (vertical)",
                      cap_t=pin_cap, cap_c=pin_cap, mode_t=pin_mode, mode_c=pin_mode)
            m.support(f"AXy{end}", h, (0, 1, 0), member="axle stub", loc=f"hub {end} axle stub (horizontal)",
                      cap_t=pin_cap, cap_c=pin_cap, mode_t=pin_mode, mode_c=pin_mode)
        m.support("AXx", "HA", (1, 0, 0), member="axle", nocheck=True)
        m.fix("HA", (3,))                 # gear + closed stop at A: rotation about the tilt axis
        m.fix("HB", (3,))                 # closed stop at B
        self.load_nodes = [(f"N{NSEG // 2}", 1.0)]
        # planks cantilever 16.5 mm each side of the spine under the block
        n_pl = 80.0 / 12.6
        S_pl = 10 * 2 ** 2 / 6
        M_per_P = (1 / n_pl) * (16.5 / 57.0) * 8.25
        self.local_checks.append(dict(name="deck_planks", loc="deck planks under the loading block", member="deck plank",
                                      mode="plank bending (cantilever off the spine)", P_cap=M.WOOD.fb * S_pl / M_per_P,
                                      source="hand calculation (cantilever plank)"))
        self.mech = Mechanism(crank_r=30.0, friction=0.15, note="Gear sector 40T / pinion 12T on hub A")
        self.template_spec = (("spine", "deck"), None, (0, 1), "D09 deck spine + plank layout, plan view 1:1")
        self.section_x2 = XA + 5.0

    def pose(self, group, s):
        if group == "deck":
            return T_rot("x", -TILT * s)
        if group == "pinion":
            return T_rot("x", TILT * s * SEC_T / PIN_T, about=(0, YPIN, 0))
        return np.eye(4)

    def input_angle(self, s):
        return TILT * s * SEC_T / PIN_T
