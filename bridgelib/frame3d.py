"""Linear-elastic 3-D frame / truss solver with tension-only and
compression-only members (strings, bearing contacts, lift-off supports).

This is a small direct-stiffness code written for this repository:

* 6 DOF per node (ux, uy, uz, rx, ry, rz)
* 'truss' elements carry axial force only (pin-jointed glued sticks, skewers,
  strings, links)
* 'beam' elements are 3-D Euler-Bernoulli frame elements (box beams, arches,
  PLA brackets modelled as beams)
* elements may be 'tension' only (strings) or 'compression' only (contacts,
  seats, roller supports); an active-set iteration switches them off when the
  sign is wrong
* supports are modelled as stiff truss links to fixed ground nodes, so their
  reactions appear as ordinary element forces and can be capacity-checked

It is verified against closed-form results in tests/test_frame3d.py.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


@dataclass
class Elem:
    name: str
    i: int
    j: int
    kind: str = "truss"          # truss | beam
    E: float = 10_000.0
    A: float = 20.0
    Iy: float = 1.0              # about local y (bending in local x-z plane)
    Iz: float = 1.0              # about local z (bending in local x-y plane)
    J: float = 1.0
    G: float = 700.0
    mode: str = "both"           # both | tension | compression
    EA_eff: float | None = None  # overrides E*A for axial stiffness (joint compliance)
    ref: tuple = (0.0, 0.0, 1.0) # vector defining local x-z plane for beams
    info: dict = field(default_factory=dict)  # capacity / labelling data


class Model:
    def __init__(self):
        self.xyz: list[np.ndarray] = []
        self.names: list[str] = []
        self.index: dict[str, int] = {}
        self.elems: list[Elem] = []
        self.fixed: set[tuple[int, int]] = set()

    # ------------------------------------------------------------ building
    def node(self, name, xyz=None):
        if name in self.index:
            return self.index[name]
        if xyz is None:
            raise KeyError(name)
        self.index[name] = len(self.xyz)
        self.xyz.append(np.asarray(xyz, float))
        self.names.append(name)
        return self.index[name]

    def fix(self, n, dofs=(0, 1, 2, 3, 4, 5)):
        n = self.node(n) if isinstance(n, str) else n
        for d in dofs:
            self.fixed.add((n, d))

    def merge(self, keep, drop):
        """Join node `drop` into node `keep` (pinned joint). The orphan node is fixed."""
        a = self.node(keep); b = self.node(drop)
        for e in self.elems:
            if e.i == b:
                e.i = a
            if e.j == b:
                e.j = a
        self.fix(b)

    def add(self, elem: Elem):
        self.elems.append(elem)
        return elem

    def truss(self, name, a, b, EA, mode="both", **info):
        i = self.node(a) if isinstance(a, str) else a
        j = self.node(b) if isinstance(b, str) else b
        return self.add(Elem(name, i, j, "truss", E=1.0, A=EA, mode=mode, info=info))

    def beam(self, name, a, b, E, A, Iy, Iz, J, G=None, ref=(0, 0, 1), **info):
        i = self.node(a) if isinstance(a, str) else a
        j = self.node(b) if isinstance(b, str) else b
        return self.add(Elem(name, i, j, "beam", E=E, A=A, Iy=Iy, Iz=Iz, J=J,
                             G=G if G else E / 16, ref=ref, info=info))

    def support(self, name, node, direction, k=1e6, mode="both", **info):
        """Stiff link from `node` to a new fixed ground node along `direction`.
        Positive element force (tension) means the support pulls the node toward
        the ground node.  The ground node is placed on the -direction side, so a
        compression link pushes the node in +direction (e.g. direction=(0,0,1)
        for a seat pushing up)."""
        n = self.node(node) if isinstance(node, str) else node
        d = np.asarray(direction, float)
        d /= np.linalg.norm(d)
        g = self.node(f"GND_{name}", self.xyz[n] - 10.0 * d)
        self.fix(g)
        return self.truss(name, g, n, k * 10.0, mode=mode, support=True, direction=tuple(d), **info)

    # ------------------------------------------------------------ solving
    def _elem_k(self, e: Elem, X):
        xi, xj = X[e.i], X[e.j]
        d = xj - xi
        L = float(np.linalg.norm(d))
        ex = d / L
        ref = np.asarray(e.ref, float)
        if abs(np.dot(ref / np.linalg.norm(ref), ex)) > 0.99:
            ref = np.array([1.0, 0, 0]) if abs(ex[0]) < 0.9 else np.array([0, 1.0, 0])
        ey = np.cross(ref, ex)
        ey /= np.linalg.norm(ey)
        ez = np.cross(ex, ey)
        R = np.vstack([ex, ey, ez])
        EA = e.EA_eff if e.EA_eff is not None else e.E * e.A
        k = np.zeros((12, 12))
        a = EA / L
        k[0, 0] = k[6, 6] = a
        k[0, 6] = k[6, 0] = -a
        if e.kind == "beam":
            E, G = e.E, e.G
            # bending in local x-y (about z): uses Iz, dofs uy(1,7) rz(5,11)
            c1 = 12 * E * e.Iz / L**3; c2 = 6 * E * e.Iz / L**2; c3 = 4 * E * e.Iz / L; c4 = 2 * E * e.Iz / L
            for (p, q, v) in [(1, 1, c1), (1, 5, c2), (1, 7, -c1), (1, 11, c2),
                              (5, 5, c3), (5, 7, -c2), (5, 11, c4),
                              (7, 7, c1), (7, 11, -c2), (11, 11, c3)]:
                k[p, q] = k[q, p] = v
            # bending in local x-z (about y): uses Iy, dofs uz(2,8) ry(4,10)
            c1 = 12 * E * e.Iy / L**3; c2 = 6 * E * e.Iy / L**2; c3 = 4 * E * e.Iy / L; c4 = 2 * E * e.Iy / L
            for (p, q, v) in [(2, 2, c1), (2, 4, -c2), (2, 8, -c1), (2, 10, -c2),
                              (4, 4, c3), (4, 8, c2), (4, 10, c4),
                              (8, 8, c1), (8, 10, c2), (10, 10, c3)]:
                k[p, q] = k[q, p] = v
            t = G * e.J / L
            k[3, 3] = k[9, 9] = t
            k[3, 9] = k[9, 3] = -t
        Tm = np.zeros((12, 12))
        for b in range(4):
            Tm[3 * b:3 * b + 3, 3 * b:3 * b + 3] = R
        return Tm.T @ k @ Tm, k, Tm, L

    def solve(self, loads: np.ndarray, stiff_scale=None, max_iter=40):
        """loads: (n_nodes, 6) array. Returns dict with displacements (n,6),
        element axial forces N (tension +), local end forces, active flags."""
        n = len(self.xyz)
        X = np.array(self.xyz)
        ndof = 6 * n
        active = np.array([True] * len(self.elems))
        cache = [self._elem_k(e, X) for e in self.elems]
        free_mask = np.ones(ndof, bool)
        for (nd, d) in self.fixed:
            free_mask[6 * nd + d] = False
        F = loads.reshape(-1).astype(float)
        scale = np.ones(len(self.elems)) if stiff_scale is None else stiff_scale
        for it in range(max_iter):
            rows, cols, vals = [], [], []
            for ei, (e, (kg, _, _, _)) in enumerate(zip(self.elems, cache)):
                s = scale[ei] * (1.0 if active[ei] else 1e-9)
                idx = np.r_[6 * e.i:6 * e.i + 6, 6 * e.j:6 * e.j + 6]
                rr, cc = np.meshgrid(idx, idx, indexing="ij")
                rows.append(rr.ravel()); cols.append(cc.ravel()); vals.append((kg * s).ravel())
            # tiny rotational springs on every node so pure-truss nodes are not singular
            rot = np.arange(ndof).reshape(n, 6)[:, 3:].ravel()
            rows.append(rot); cols.append(rot); vals.append(np.full(rot.size, 1e-2))
            K = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                              shape=(ndof, ndof)).tocsr()
            fm = free_mask
            Kff = K[fm][:, fm]
            u = np.zeros(ndof)
            u[fm] = spla.spsolve(Kff.tocsc(), F[fm])
            # element forces
            N = np.zeros(len(self.elems))
            local = np.zeros((len(self.elems), 12))
            for ei, (e, (kg, kl, Tm, L)) in enumerate(zip(self.elems, cache)):
                idx = np.r_[6 * e.i:6 * e.i + 6, 6 * e.j:6 * e.j + 6]
                ul = Tm @ u[idx]
                s = scale[ei] * (1.0 if active[ei] else 1e-9)
                fl = s * (kl @ ul)
                local[ei] = fl
                N[ei] = fl[6]          # axial force at end j, tension positive
            changed = False
            for ei, e in enumerate(self.elems):
                if e.mode == "tension":
                    want = N[ei] > -1e-9 if active[ei] else (self._would(ei, u, cache) > 0)
                elif e.mode == "compression":
                    want = N[ei] < 1e-9 if active[ei] else (self._would(ei, u, cache) < 0)
                else:
                    want = True
                if want != active[ei]:
                    active[ei] = want
                    changed = True
            if not changed:
                break
        return dict(u=u.reshape(n, 6), N=N, local=local, active=active, iters=it + 1)

    def _would(self, ei, u, cache):
        """Axial force element ei would carry if it were active (sign test)."""
        e = self.elems[ei]
        kg, kl, Tm, L = cache[ei]
        idx = np.r_[6 * e.i:6 * e.i + 6, 6 * e.j:6 * e.j + 6]
        ul = Tm @ u[idx]
        return (ul[6] - ul[0])

    def lengths(self):
        X = np.array(self.xyz)
        return np.array([np.linalg.norm(X[e.j] - X[e.i]) for e in self.elems])


def beam_moments(local_forces):
    """Max |My|, |Mz|, |T|, |Vy|, |Vz| from a 12-vector of local end forces."""
    f = local_forces
    My = max(abs(f[4]), abs(f[10]))
    Mz = max(abs(f[5]), abs(f[11]))
    T = abs(f[3])
    Vy = abs(f[1])
    Vz = abs(f[2])
    return My, Mz, T, Vy, Vz
