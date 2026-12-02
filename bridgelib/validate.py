"""Geometry validation: watertight meshes, printer build volume, interference."""
from __future__ import annotations

import importlib.util
import itertools
import sys
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
BUILD_MAX = 245.0


def load_design(slug):
    path = ROOT / slug / "cad" / "source" / "design.py"
    spec = importlib.util.spec_from_file_location(f"design_{slug.replace('-', '_')}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod.Design()


def _skip_pair(a, b):
    kinds = {a.kind, b.kind}
    if any(b.name.startswith(x) for x in a.pass_through) or any(a.name.startswith(x) for x in b.pass_through):
        return True        # pin through a drilled 3.2 mm hole (documented in the assembly steps)
    if "string" in kinds and (kinds & {"pla", "string", "steel"}):
        return True        # strings are tied to / wrapped round printed parts by design
    if a.group.startswith("dyn:") or b.group.startswith("dyn:"):
        return True        # winch lines are straight-line approximations
    if "fixture" in kinds and (kinds & {"pla"}):
        return True        # printed supports stand on the abutments (contact)
    if a.kind == "fixture" and b.kind == "fixture":
        return True
    return False


def interference(design, s=0.0, tol=1.0, skip_kinds=()):
    """Return list of (part_a, part_b, overlap_mm3) with overlap > tol at opening s."""
    items = []
    for p, T in design.parts_at(s):
        if p.kind in skip_kinds:
            continue
        m = p.mesh_at(T)
        items.append((p, m, m.bounds))
    hits = []
    n = len(items)
    B = np.array([it[2] for it in items])            # (n, 2, 3)
    for i in range(n):
        lo, hi = B[i]
        cand = np.where(np.all(B[i + 1:, 0] < hi - 0.05, axis=1) & np.all(B[i + 1:, 1] > lo + 0.05, axis=1))[0] + i + 1
        for j in cand:
            pa, ma, _ = items[i]
            pb, mb, _ = items[j]
            if _skip_pair(pa, pb):
                continue
            try:
                inter = trimesh.boolean.intersection([ma, mb], engine="manifold")
                v = abs(inter.volume) if inter is not None and len(inter.faces) else 0.0
            except Exception:
                v = -1.0
            if v > tol or v < 0:
                hits.append((pa.name, pb.name, round(v, 2)))
    return hits


def mesh_report(design):
    """Watertightness and build-volume fit of every unique part."""
    seen = {}
    for p in design.parts:
        if p.pid in seen or p.kind == "fixture":
            continue
        m = p.local_mesh
        ext = np.sort(m.extents)[::-1]
        seen[p.pid] = dict(pid=p.pid, name=p.name, kind=p.kind, watertight=bool(m.is_watertight),
                           volume_ok=bool(m.is_volume), extents=ext.round(1).tolist(),
                           fits_printer=bool(ext.max() <= BUILD_MAX) if p.kind == "pla" else None)
    return list(seen.values())
