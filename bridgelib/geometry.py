"""Part model shared by every bridge.

A Part is one physical piece (one cut stick, one skewer, one printed bracket,
one length of string ...).  Its geometry is a small *shape spec* in local
coordinates plus a 4x4 placement.  The same spec produces

* a triangle mesh (trimesh) for STL export, renders, animation, interference
  checks and mass properties, and
* a CadQuery solid for STEP export.

Wooden pieces are boxes / clipped prisms (sticks) and cylinders (skewers);
printed parts are real CadQuery models (see pla.py).
"""
from __future__ import annotations

import functools
import math
from dataclasses import dataclass, field

import numpy as np
import trimesh

from . import materials as M

# ---------------------------------------------------------------- transforms

def T_translate(x=0.0, y=0.0, z=0.0):
    T = np.eye(4)
    T[:3, 3] = (x, y, z)
    return T


def T_rot(axis, angle_deg, about=(0.0, 0.0, 0.0)):
    """Rotation about an axis ('x','y','z' or 3-vector) through point `about`."""
    if isinstance(axis, str):
        axis = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    R = trimesh.transformations.rotation_matrix(math.radians(angle_deg), axis, point=about)
    return R


def T_align_x(p1, p2):
    """Transform placing a local +x-axis shape centred at the origin so it runs p1->p2."""
    p1 = np.asarray(p1, float)
    p2 = np.asarray(p2, float)
    d = p2 - p1
    L = np.linalg.norm(d)
    x = d / L
    ref = np.array([0, 0, 1.0]) if abs(x[2]) < 0.9 else np.array([0, 1.0, 0])
    y = np.cross(ref, x)
    y /= np.linalg.norm(y)
    z = np.cross(x, y)
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2] = x, y, z
    T[:3, 3] = (p1 + p2) / 2
    return T


def apply(T, pts):
    pts = np.asarray(pts, float)
    return pts @ T[:3, :3].T + T[:3, 3]


# ---------------------------------------------------------------- shape specs
# Specs are hashable tuples so meshes / solids can be cached.

def Box(lx, ly, lz):
    return ("box", round(lx, 4), round(ly, 4), round(lz, 4))


def Cyl(d, length, sections=12):
    """Cylinder along local x, centred."""
    return ("cyl", round(d, 4), round(length, 4), sections)


def Prism(poly_xz, ly):
    """Convex polygon in the local x-z plane, extruded symmetrically along y."""
    pts = tuple((round(float(x), 4), round(float(z), 4)) for x, z in poly_xz)
    return ("prism", pts, round(ly, 4))


def CQ(builder, **params):
    """A printed part built by pla.<builder>(**params)."""
    return ("cq", builder, tuple(sorted(params.items())))


def clip_convex(poly, a, b, c):
    """Sutherland-Hodgman clip of a convex polygon to the half-plane a*x+b*z <= c."""
    out = []
    n = len(poly)
    for i in range(n):
        P, Q = poly[i], poly[(i + 1) % n]
        fp = a * P[0] + b * P[1] - c
        fq = a * Q[0] + b * Q[1] - c
        if fp <= 0:
            out.append(P)
        if fp * fq < 0:
            t = fp / (fp - fq)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out


@functools.lru_cache(maxsize=None)
def mesh_of(spec) -> trimesh.Trimesh:
    kind = spec[0]
    if kind == "box":
        m = trimesh.creation.box(extents=spec[1:4])
    elif kind == "cyl":
        _, d, L, sec = spec
        m = trimesh.creation.cylinder(radius=d / 2, height=L, sections=sec)
        m.apply_transform(T_rot("y", 90))
    elif kind == "prism":
        _, pts, ly = spec
        pts = np.array(pts)
        n = len(pts)
        # ensure CCW in x-z when viewed from +y ... build both caps explicitly
        area = 0.5 * np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1])
        if area < 0:
            pts = pts[::-1]
        v = np.vstack([np.c_[pts[:, 0], np.full(n, -ly / 2), pts[:, 1]],
                       np.c_[pts[:, 0], np.full(n, ly / 2), pts[:, 1]]])
        f = []
        for i in range(1, n - 1):              # caps (fan, convex)
            f.append([0, i, i + 1])            # y = -ly/2
            f.append([n, n + i + 1, n + i])    # y = +ly/2
        for i in range(n):                     # sides
            j = (i + 1) % n
            f.append([i, n + i, j])
            f.append([j, n + i, n + j])
        m = trimesh.Trimesh(v, np.array(f), process=True)
        trimesh.repair.fix_normals(m)
    elif kind == "cq":
        solid = cq_of(spec)
        verts, tris = solid.tessellate(0.08, 0.35)
        m = trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in verts]), np.array(tris), process=True)
        trimesh.repair.fix_normals(m)
    else:
        raise ValueError(kind)
    return m


@functools.lru_cache(maxsize=None)
def cq_of(spec):
    import cadquery as cq
    kind = spec[0]
    if kind == "box":
        return cq.Workplane().box(*spec[1:4]).val()
    if kind == "cyl":
        _, d, L, _ = spec
        return cq.Workplane("YZ").circle(d / 2).extrude(L / 2, both=True).val()
    if kind == "prism":
        _, pts, ly = spec
        # XZ workplane normal is -Y; extrude both ways for symmetric thickness
        return cq.Workplane("XZ").polyline(list(pts)).close().extrude(ly / 2, both=True).val()
    if kind == "cq":
        from . import pla
        _, builder, params = spec
        return getattr(pla, builder)(**dict(params)).val()
    raise ValueError(kind)


# ---------------------------------------------------------------- Part

KIND_COLORS = {
    "wood": (0.86, 0.71, 0.49),
    "skewer": (0.78, 0.62, 0.38),
    "string": (0.20, 0.20, 0.22),
    "pla": (0.15, 0.49, 0.88),      # series-1 blue
    "steel": (0.55, 0.57, 0.60),
    "fixture": (0.80, 0.80, 0.78),
}


@dataclass
class Part:
    name: str                 # unique instance name
    pid: str                  # BOM / part-type id, identical geometry shares a pid
    kind: str                 # wood | skewer | string | pla | steel | fixture
    spec: tuple               # shape spec
    T: np.ndarray             # placement in the bridge's closed-state frame
    desc: str = ""
    category: str = ""        # chord, web, deck, brace, pin, bracket, mechanism ...
    group: str = "fixed"      # motion group (see Bridge.pose)
    step: int = 1             # assembly step number
    cut_len: float = 0.0      # wood/skewer/string: stock length consumed, mm
    glue_area: float = 0.0    # mm^2 of glued overlap attributed to this piece
    explode: tuple = (0.0, 0.0, 0.0)
    print_settings: dict = field(default_factory=dict)
    color: tuple | None = None
    pass_through: tuple = ()  # name prefixes of wood parts this pin goes through a drilled hole in

    @property
    def mesh(self) -> trimesh.Trimesh:
        m = mesh_of(self.spec).copy()
        m.apply_transform(self.T)
        return m

    def mesh_at(self, T_world):
        m = mesh_of(self.spec).copy()
        m.apply_transform(T_world @ self.T)
        return m

    @property
    def local_mesh(self):
        return mesh_of(self.spec)

    @property
    def volume(self):
        return abs(mesh_of(self.spec).volume)

    @property
    def rgb(self):
        return self.color or KIND_COLORS[self.kind]

    @property
    def printable(self):
        return self.kind == "pla"


# ---------------------------------------------------------------- builders

def stick_piece(name, pid, p_center, length, axis="x", on_edge=True, rot_deg=0.0, **kw):
    """A square-cut stick piece.

    axis: direction of the stick length.  on_edge=True puts the 10 mm width
    vertical (z) for x/y-axis sticks; False lays it flat.
    """
    L, W, Tt = length, M.STICK_W, M.STICK_T
    if axis == "x":
        spec = Box(L, Tt, W) if on_edge else Box(L, W, Tt)
    elif axis == "y":
        spec = Box(Tt, L, W) if on_edge else Box(W, L, Tt)
    else:  # z
        spec = Box(Tt, W, L) if on_edge else Box(W, Tt, L)
    T = T_translate(*p_center)
    if rot_deg:
        T = T @ T_rot("y", rot_deg)
    kw.setdefault("cut_len", length)
    return Part(name, pid, "wood", spec, T, **kw)


def skewer_piece(name, pid, p1, p2, **kw):
    L = float(np.linalg.norm(np.subtract(p2, p1)))
    kw.setdefault("cut_len", L)
    return Part(name, pid, "skewer", Cyl(M.SKEWER_D, L, 10), T_align_x(p1, p2), **kw)


def string_piece(name, pid, pts, tie_allow=40.0, **kw):
    """A string running through a polyline of points; one Part per straight run
    is returned (list).  cut_len of the first run carries the tie allowance."""
    parts = []
    total = 0.0
    for i in range(len(pts) - 1):
        L = float(np.linalg.norm(np.subtract(pts[i + 1], pts[i])))
        total += L
        parts.append(Part(f"{name}_r{i}", pid, "string", Cyl(M.STRING_D, L, 6),
                          T_align_x(pts[i], pts[i + 1]), cut_len=L, **kw))
    if parts:
        parts[0].cut_len += 2 * tie_allow
    return parts


def pla_part(name, pid, builder, T, desc="", **params):
    from . import pla
    settings = pla.PRINT.get(builder, {})
    return Part(name, pid, "pla", CQ(builder, **params), T, desc=desc,
                print_settings=settings)


def web_prism(p1, p2, z_lo, z_hi, width=M.STICK_W, ly=M.STICK_T, x_lo=-1e9, x_hi=1e9):
    """A stick laid between truss nodes p1=(x,z), p2=(x,z) in the x-z plane,
    clipped to the chord band z_lo..z_hi (outer edges of the two chords).
    Returns (Prism spec, cut length along stick axis)."""
    (x1, z1), (x2, z2) = p1, p2
    dx, dz = x2 - x1, z2 - z1
    L = math.hypot(dx, dz)
    ux, uz = dx / L, dz / L
    nx, nz = -uz, ux
    ext = 30.0
    a = (x1 - ux * ext, z1 - uz * ext)
    b = (x2 + ux * ext, z2 + uz * ext)
    h = width / 2
    poly = [(a[0] + nx * h, a[1] + nz * h), (b[0] + nx * h, b[1] + nz * h),
            (b[0] - nx * h, b[1] - nz * h), (a[0] - nx * h, a[1] - nz * h)]
    poly = clip_convex(poly, 0, 1, z_hi)
    poly = clip_convex(poly, 0, -1, -z_lo)
    poly = clip_convex(poly, 1, 0, x_hi)
    poly = clip_convex(poly, -1, 0, -x_lo)
    pts = np.array(poly)
    proj = pts @ np.array([ux, uz])
    cut = float(proj.max() - proj.min())
    return Prism(pts, ly), cut
