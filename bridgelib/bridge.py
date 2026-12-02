"""Bridge base class and the analysis pipeline shared by all ten designs.

Analysis summary (details in docs/engineering-report.md)
-------------------------------------------------------
1. Structural model: 3-D frame/truss (frame3d.Model) of the CLOSED bridge.
2. Loads: self-weight of every part (from CAD volumes x density) plus a
   midspan test load P applied through a 60 x 57 mm loading block.
3. P is increased in steps; tension-only strings / compression-only bearings
   are re-solved at every step (so the response can be non-linear).
4. At each step every checked member gets a utilisation = demand / capacity.
   The predicted failure load is the P at which the first utilisation reaches
   1.0.  Local checks that do not depend on the frame model (deck planks
   under the loading block) are added analytically.
5. Recommended working load = failure load / 2.5 (hot-glued craft wood).
6. Deflection band: stiffness of every wood/glue member scaled by 0.75 and
   1.30 to bracket the uncertainty in stick modulus and glue-joint slip.

All results are ESTIMATES (analytical + numerical).  Nothing here has been
physically tested.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from . import materials as M
from .frame3d import Model, beam_moments
from .geometry import Part, apply

FOS_WORKING = 2.5
LOAD_BLOCK = (60.0, 57.0)    # loading block footprint (x, y) mm


@dataclass
class Mechanism:
    """How the bridge is driven, for the opening-torque estimate."""
    crank_r: float = 30.0            # handle radius, mm
    input_deg: float = 360.0         # total crank rotation for s = 0 -> 1 (or callable)
    friction: float = 0.15           # fraction added to |dU/dphi| for bearing/string friction
    const_torque: float = 0.0        # N*mm constant drag (horizontal mechanisms)
    note: str = ""


class BridgeDesign:
    id = 0
    slug = ""
    title = ""
    tagline = ""
    open_label = "open"
    seats = ""
    # descriptive text blocks (markdown) filled by each design
    concept = ""
    mechanism_text = ""
    operation_text = ""
    lock_text = ""
    automation_text = ""
    assumptions = []
    complexity_extra = 0      # e.g. number of gear meshes, linkages
    motion_joints = 0         # joints with relative motion (pins, slides, rolls)

    def __init__(self):
        self.parts: list[Part] = []
        self.model = Model()
        self.load_nodes: list[tuple[str, float]] = []
        self.local_checks: list[dict] = []
        self.ballast_nuts = 0
        self.extra_dead: dict[str, float] = {}     # node -> extra downward N (ballast etc.)
        self.mech = Mechanism()
        self.groups = ["fixed"]
        self.dyn: dict = {}
        self.node_checks: list[dict] = []
        self.torque_groups = None
        self.drive_count = 1
        self.build()
        self._assign_ids()

    # ----------------------------------------------------------- to override
    def build(self):
        raise NotImplementedError

    def pose(self, group: str, s: float) -> np.ndarray:
        return np.eye(4)

    def input_angle(self, s):
        """Crank angle (deg) at opening fraction s."""
        return self.mech.input_deg * s

    # ----------------------------------------------------------- helpers
    def add(self, p):
        if isinstance(p, list):
            self.parts.extend(p)
        else:
            self.parts.append(p)
        return p

    def _assign_ids(self):
        """Give identical pieces a shared part id (W01, S01, R01, P01 ...)."""
        buckets: dict = {}
        prefix = {"wood": "W", "skewer": "S", "string": "R", "pla": "P", "steel": "H", "fixture": "F"}
        for p in self.parts:
            if p.pid:
                continue
            if p.kind == "wood":
                key = (p.kind, p.category, p.desc, p.spec[0], round(p.cut_len * 2) / 2,
                       p.spec[1:4] if p.spec[0] == "box" else round(abs(p.local_mesh.volume)))
            elif p.kind in ("skewer",):
                key = (p.kind, p.category, round(p.cut_len))
            elif p.kind == "string":
                key = (p.kind, p.desc)
            else:
                key = (p.kind, p.spec)
            buckets.setdefault(key, []).append(p)
        counters = {}
        order = sorted(buckets.items(), key=lambda kv: (["wood", "skewer", "string", "pla", "steel", "fixture"].index(kv[0][0]),
                                                         kv[1][0].step, kv[1][0].category, kv[1][0].desc))
        for key, plist in order:
            k = key[0]
            counters[k] = counters.get(k, 0) + 1
            pid = f"{prefix[k]}{counters[k]:02d}"
            for p in plist:
                p.pid = pid

    def moving_groups(self):
        return [g for g in self.groups if g != "fixed"]

    # ---- strings whose length changes (winch lines, counterweight ropes)
    def dyn_string(self, name, endA, endB, desc, category="mechanism", step=4, allowance=40.0):
        """endA / endB: (group, point in the closed frame).  The string is a
        straight run between the two moving points at every opening s."""
        from .geometry import Cyl
        g = f"dyn:{name}"
        self.dyn[g] = (endA, endB)
        A, B = self._dyn_ends(g, 0.0)
        T0 = self._dyn_T(A, B)
        p = Part(name, "", "string", Cyl(M.STRING_D, 1.0, 6), T0, desc=desc, category=category, group=g, step=step)
        p.cut_len = max(np.linalg.norm(np.subtract(*self._dyn_ends(g, si))) for si in np.linspace(0, 1, 21)) + allowance
        self.add(p)
        return p

    def _dyn_ends(self, g, s):
        (ga, pa), (gb, pb) = self.dyn[g]
        A = apply(self.pose(ga, s), [pa])[0]
        B = apply(self.pose(gb, s), [pb])[0]
        return A, B

    @staticmethod
    def _dyn_T(A, B):
        from .geometry import T_align_x
        L = max(float(np.linalg.norm(np.subtract(B, A))), 0.5)
        Sx = np.diag([L, 1.0, 1.0, 1.0])
        return T_align_x(A, B) @ Sx

    def parts_at(self, s):
        """(part, world transform) at opening fraction s."""
        out = []
        for p in self.parts:
            if p.group.startswith("dyn:"):
                A, B = self._dyn_ends(p.group, s)
                out.append((p, self._dyn_T(A, B) @ np.linalg.inv(p.T)))
            else:
                out.append((p, self.pose(p.group, s)))
        return out

    # ----------------------------------------------------------- mass
    def part_mass(self, p: Part) -> float:
        V = p.volume / 1000.0  # cm^3
        if p.kind == "string":
            return p.cut_len * math.pi * M.STRING_D ** 2 / 4 * M.STRING.density / 1000.0
        if p.kind == "pla":
            return pla_mass(p)
        if p.kind == "fixture":
            return 0.0
        return V * M.MATERIALS[p.kind].density

    def glue_mass(self):
        area = sum(p.glue_area for p in self.parts)
        return area * M.GLUE_FILM * 1.3 * M.GLUE.density / 1000.0

    def mass_summary(self):
        out = {"wood": 0.0, "skewer": 0.0, "string": 0.0, "pla": 0.0, "steel": 0.0}
        for p in self.parts:
            if p.kind in out:
                out[p.kind] += self.part_mass(p)
        out["glue"] = self.glue_mass()
        out["bridge_total"] = sum(v for k, v in out.items() if k != "steel")
        out["with_ballast"] = out["bridge_total"] + out["steel"]
        out["structure_wood"] = out["wood"] + out["skewer"]
        return out

    def group_cg(self, group, s):
        """Mass (g) and world CG of a motion group at opening s."""
        m_tot, mx = 0.0, np.zeros(3)
        T = self.pose(group, s)
        for p in self.parts:
            if p.group != group:
                continue
            m = self.part_mass(p)
            if m <= 0:
                continue
            c = apply(T @ p.T, [p.local_mesh.center_mass])[0]
            m_tot += m
            mx += m * c
        if group in getattr(self, "group_glue_share", {}):
            pass
        return m_tot, (mx / m_tot if m_tot else mx)

    # ----------------------------------------------------------- dead load
    def apply_dead(self, loads):
        """Distribute each part's weight to the nearest structural node of its group
        (closed state).  Ballast/extra point loads from self.extra_dead."""
        X = np.array(self.model.xyz)
        names = self.model.names
        grp_nodes: dict = {}
        for e in self.model.elems:
            g = e.info.get("group")
            if g is None or e.info.get("support"):
                continue
            grp_nodes.setdefault(g, set()).update([e.i, e.j])
        glue_per_area = M.GLUE_FILM * 1.3 * M.GLUE.density / 1000.0
        for p in self.parts:
            if p.kind in ("fixture", "steel") or p.group == "fixed" and p.kind != "wood":
                pass
            m = self.part_mass(p) + p.glue_area * glue_per_area
            if m <= 0 or p.kind in ("fixture", "steel"):
                continue
            nodes = grp_nodes.get(p.group)
            if not nodes:
                continue                         # part not carried by the analysed structure
            nodes = np.array(sorted(nodes))
            c = apply(p.T, [p.local_mesh.center_mass])[0]
            d = np.linalg.norm(X[nodes] - c, axis=1)
            near = nodes[d <= d.min() + 1.5]          # split ties (e.g. a plank midway between girders)
            loads[near, 2] -= m * M.G / len(near)
        for nd, F in self.extra_dead.items():
            loads[self.model.node(nd), 2] -= F
        return loads

    def live_unit(self):
        """Unit (1 N total) live load vector from self.load_nodes."""
        L = np.zeros((len(self.model.xyz), 6))
        tot = sum(w for _, w in self.load_nodes)
        for nd, w in self.load_nodes:
            L[self.model.node(nd), 2] -= w / tot
        return L

    # ----------------------------------------------------------- utilisation
    def utilisation(self, res):
        """Utilisation per element (np.array) for a solve result."""
        u = np.zeros(len(self.model.elems))
        for k, e in enumerate(self.model.elems):
            info = e.info
            if info.get("nocheck"):
                continue
            N = res["N"][k]
            if not res["active"][k]:
                N = 0.0
            if e.mode == "tension":
                N = max(N, 0.0)
            elif e.mode == "compression":
                N = min(N, 0.0)
            if e.kind == "beam" and "beam" in info:
                b = info["beam"]
                My, Mz, T, Vy, Vz = beam_moments(res["local"][k])
                fa = b["ft"] if N > 0 else b["fc"]
                ua = abs(N) / (b["A"] * fa) if fa else 0
                ub = My / b["Sy"] / b["fb"] + Mz / b["Sz"] / b["fb"]
                us = max(Vy, Vz) / b["Vcap"] if b.get("Vcap") else 0
                ut = T / b["Tcap"] if b.get("Tcap") else 0
                ubuck = (-N / b["Pcr"]) if (N < 0 and b.get("Pcr")) else 0
                u[k] = max(ua + ub, us, ut, ubuck)
                continue
            if N >= 0:
                ct = info.get("cap_t", math.inf)
                u[k] = N / ct if ct else (0 if N < 1e-6 else math.inf)
            else:
                cc = info.get("cap_c", math.inf)
                u[k] = -N / cc if cc else math.inf
        return u

    def node_utils(self, res):
        """Pin / joint checks: resultant of the axial forces of the listed elements
        acting on a node, divided by the joint capacity."""
        out = []
        X = np.array(self.model.xyz)
        names = {e.name: k for k, e in enumerate(self.model.elems)}
        for c in self.node_checks:
            n = self.model.node(c["node"])
            F = np.zeros(3)
            for en in c["elems"]:
                k = names[en]
                e = self.model.elems[k]
                if not res["active"][k]:
                    continue
                other = e.j if e.i == n else e.i
                d = X[other] - X[n]
                d /= np.linalg.norm(d)
                F += res["N"][k] * d
            comp = c.get("component")
            val = abs(F[comp]) if comp is not None else np.linalg.norm(F)
            out.append(val / c["cap"])
        return np.array(out)

    def governing_mode(self, k, res):
        e = self.model.elems[k]
        info = e.info
        if e.kind == "beam" and "beam" in info:
            return info.get("mode_b", "bending / combined stress")
        N = res["N"][k]
        return info.get("mode_t" if N >= 0 else "mode_c", "")

    # ----------------------------------------------------------- analysis
    def analyse(self, n_steps=28):
        model = self.model
        nn = len(model.xyz)
        dead = self.apply_dead(np.zeros((nn, 6)))
        unit = self.live_unit()
        load_idx = [model.node(n) for n, _ in self.load_nodes]
        wts = np.array([w for _, w in self.load_nodes])
        wts = wts / wts.sum()

        def run(P, scale=None):
            res = model.solve(dead + P * unit, stiff_scale=scale)
            u = np.r_[self.utilisation(res), self.node_utils(res)]
            d = -float(np.dot(wts, res["u"][load_idx, 2]))
            return res, u, d

        res0, u0, d0 = run(0.0)
        Pref = 50.0
        res1, u1, d1 = run(Pref)
        slope = (u1 - u0) / Pref
        with np.errstate(divide="ignore", invalid="ignore"):
            est = np.where(slope > 1e-12, (1 - u0) / slope, np.inf)
        local_min = min([c["P_cap"] for c in self.local_checks], default=np.inf)
        P_est = float(min(np.nanmin(est), local_min))
        if not np.isfinite(P_est) or P_est <= 0:
            P_est = 500.0
        Pmax = 1.25 * P_est
        Ps = np.linspace(0, Pmax, n_steps)
        U, D = [], []
        last = None
        for P in Ps:
            r, u, d = run(P)
            U.append(u)
            D.append(d)
            last = r
        U = np.array(U)
        D = np.array(D)
        # per-element failure load by interpolation of the first crossing
        fail = np.full(U.shape[1], np.inf)
        for k in range(U.shape[1]):
            col = U[:, k]
            idx = np.where(col >= 1.0)[0]
            if len(idx):
                i = idx[0]
                if i == 0:
                    fail[k] = 0.0
                else:
                    fail[k] = Ps[i - 1] + (1 - col[i - 1]) * (Ps[i] - Ps[i - 1]) / (col[i] - col[i - 1])
            elif slope[k] > 1e-12:
                fail[k] = Pmax + (1 - col[-1]) / max((col[-1] - col[-2]) / (Ps[-1] - Ps[-2]), 1e-12)
        modes = []
        ne = len(model.elems)
        for c_i, c in enumerate(self.node_checks):
            k = ne + c_i
            if np.isfinite(fail[k]):
                modes.append(dict(element=c["node"], member=c.get("member", "joint"), location=c["loc"],
                                  mode=c["mode"], P_fail=float(fail[k]), group="", source="3-D frame model (joint)"))
        for k, e in enumerate(model.elems):
            if e.info.get("nocheck") or not np.isfinite(fail[k]):
                continue
            # mode at the step nearest failure
            modes.append(dict(element=e.name, member=e.info.get("member", ""), location=e.info.get("loc", e.name),
                              mode=self.governing_mode(k, last), P_fail=float(fail[k]),
                              group=e.info.get("group", ""), source="3-D frame model"))
        for c in self.local_checks:
            modes.append(dict(element=c["name"], member=c.get("member", "local"), location=c["loc"],
                              mode=c["mode"], P_fail=float(c["P_cap"]), group="", source=c.get("source", "hand calculation")))
        modes.sort(key=lambda m: m["P_fail"])
        P_fail = modes[0]["P_fail"]
        # stiffness band
        is_struct = np.array([not e.info.get("support") for e in model.elems])
        band = {}
        for tag, f in (("soft", 0.75), ("stiff", 1.30)):
            sc = np.where(is_struct, f, 1.0)
            _, _, dlo = run(0.0, sc)
            _, _, dhi = run(P_fail, sc)
            band[tag] = (dlo, dhi)
        # deflection at P_fail and working load
        Pw = P_fail / FOS_WORKING
        d_fail = float(np.interp(P_fail, Ps, D)) - d0
        d_work = float(np.interp(Pw, Ps, D)) - d0
        # member forces at working load
        rw, uw, _ = run(Pw)
        # mass-weighted utilisation of checked wood members at P_fail
        rf, uf, _ = run(P_fail)
        L = model.lengths()
        num = den = 0.0
        for k, e in enumerate(model.elems):
            if e.info.get("nocheck") or e.info.get("support") or e.info.get("member") in ("bottom X string", "sway string") \
                    or e.info.get("member", "").startswith(("hub", "contact", "link")):
                continue
            w = L[k] * (e.info.get("area_for_eff") or 20.0)
            num += w * min(uf[k], 1.0)
            den += w
        eff = num / den if den else 0.0
        self.results = dict(Ps=Ps, D=D - d0, U=U, modes=modes, P_fail=P_fail, P_work=Pw,
                            d_fail=d_fail, d_work=d_work, band=band, d0=d0,
                            res_work=rw, u_work=uw, res_fail=rf, u_fail=uf, util_eff=eff,
                            dead_total=-dead[:, 2].sum())
        return self.results

    # ----------------------------------------------------------- opening torque
    def opening_torque(self, n=61):
        s = np.linspace(0, 1, n)
        U = np.zeros(n)
        for gname in (self.torque_groups or self.moving_groups()):
            for i, si in enumerate(s):
                m, c = self.group_cg(gname, si)
                U[i] += m * M.G * c[2]
        U += self.extra_potential(s)
        phi = np.radians([self.input_angle(si) for si in s])
        dU_ds = np.gradient(U, s)
        dphi_ds = np.gradient(phi, s)
        dU = np.where(np.abs(dphi_ds) > 1e-9, dU_ds / np.where(np.abs(dphi_ds) > 1e-9, dphi_ds, 1.0), 0.0)
        T = dU + np.sign(dU + 1e-12) * self.mech.friction * np.abs(dU) + self.mech.const_torque
        T_close = dU - self.mech.friction * np.abs(dU) - self.mech.const_torque
        self.torque = dict(s=s, U=U, phi_deg=np.degrees(phi), T_open=T, T_close=T_close,
                           T_max=float(np.max(np.abs(np.r_[T, T_close]))),
                           F_handle=float(np.max(np.abs(np.r_[T, T_close])) / self.mech.crank_r))
        return self.torque

    def extra_potential(self, s):
        """Potential energy (N*mm) of things not in parts (e.g. counterweight ballast)."""
        return np.zeros_like(s)

    # ----------------------------------------------------------- envelope
    NAV = dict(x=(65.0, 185.0), z=(-150.0, 30.0))

    def nav_clear(self, s=1.0):
        """Minimum clearance (mm) between the bridge at opening s and the boat
        envelope (x 65..185, from the water up to z = +30, any y).
        Positive = clear by that much, negative = intrusion depth."""
        x0, x1 = self.NAV["x"]
        ztop = self.NAV["z"][1]
        worst = math.inf
        for p, T in self.parts_at(s):
            if p.kind == "fixture":
                continue
            v = apply(T @ p.T, p.local_mesh.vertices)
            horiz = np.maximum(x0 - v[:, 0], v[:, 0] - x1)          # >0 outside the channel
            vert = v[:, 2] - ztop                                     # >0 above the envelope
            c = np.maximum(horiz, vert)
            worst = min(worst, float(c.min()))
        return worst


def pla_mass(p: Part) -> float:
    m = p.local_mesh
    V = abs(m.volume)
    shell = min(V, m.area * M.WALL_MM * 0.8)
    infill = p.print_settings.get("infill_pct", M.PRINT_DEFAULT["infill_pct"]) / 100.0
    return (shell + infill * (V - shell)) * M.PLA.density / 1000.0
