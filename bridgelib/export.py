"""STL / STEP / interactive-viewer export."""
from __future__ import annotations

import csv
import re

import numpy as np
import trimesh

from .geometry import cq_of, apply
from .render import explode_vector


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:40]


def unique_parts(design):
    seen = {}
    for p in design.parts:
        if p.kind == "fixture" or p.pid in seen:
            continue
        seen[p.pid] = p
    return list(seen.values())


def export_part_stls(design, stl_dir):
    rows = []
    counts = {}
    for p in design.parts:
        counts[p.pid] = counts.get(p.pid, 0) + 1
    for p in unique_parts(design):
        m = p.local_mesh.copy()
        if p.kind == "string":
            continue          # strings are cut to length, no model file needed
        m.apply_translation(-m.bounds.mean(axis=0))
        if p.kind == "pla":
            # rest the printed part on its largest flat face region: just drop to z=0
            m.apply_translation([0, 0, -m.bounds[0][2]])
        fn = f"{p.pid}_{slugify(p.desc or p.category)}.stl"
        m.export(stl_dir / fn)
        rows.append(dict(pid=p.pid, file=fn, kind=p.kind, printable="yes" if p.kind == "pla" else "no",
                         qty=counts[p.pid], description=p.desc))
    with open(stl_dir / "index.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows


def combined(design, s=0.0, explode=0.0, fixtures=False):
    meshes = []
    center = np.mean([apply(p.T, [p.local_mesh.center_mass])[0] for p in design.parts if p.kind != "fixture"], axis=0)
    for p, T in design.parts_at(s):
        if p.kind == "fixture" and not fixtures:
            continue
        m = p.mesh_at(T)
        if explode:
            m.apply_translation(explode * explode_vector(p, center))
        meshes.append(m)
    return trimesh.util.concatenate(meshes)


def export_assemblies(design, asm_dir, exp_dir):
    combined(design, 0.0).export(asm_dir / "assembled_closed.stl")
    combined(design, 1.0).export(asm_dir / "assembled_open.stl")
    combined(design, 0.0, fixtures=True).export(asm_dir / "assembled_closed_with_test_rig.stl")
    combined(design, 0.0, explode=1.0).export(exp_dir / "exploded.stl")


def export_step(design, step_dir):
    import cadquery as cq
    n = 0
    for p in unique_parts(design):
        if p.kind != "pla":
            continue
        cq.exporters.export(cq.Workplane().add(cq_of(p.spec)), str(step_dir / f"{p.pid}_{slugify(p.desc)}.step"))
        n += 1
    assy = cq.Assembly(name=design.slug)
    for p in design.parts:
        if p.kind == "fixture":
            continue
        from scipy.spatial.transform import Rotation
        T = p.T.copy()
        spec = p.spec
        sx = float(np.linalg.norm(T[:3, 0]))
        if abs(sx - 1.0) > 1e-6:            # stretched (winch) string: rebuild at true length
            T[:3, 0] /= sx
            spec = ("cyl", spec[1], round(spec[2] * sx, 3), spec[3])
        rv = Rotation.from_matrix(T[:3, :3]).as_rotvec()
        ang = float(np.linalg.norm(rv))
        axis = rv / ang if ang > 1e-9 else np.array([0, 0, 1.0])
        loc = cq.Location(cq.Vector(*T[:3, 3]), cq.Vector(*axis), float(np.degrees(ang)))
        assy.add(cq_of(spec), name=p.name, loc=loc, color=cq.Color(*p.rgb))
    out = step_dir / "assembly_closed.step"
    try:
        assy.export(str(out))
    except AttributeError:
        assy.save(str(out))
    return n + 1


def viewer(design, path, frames=(0.0, 0.5, 1.0)):
    import plotly.graph_objects as go
    kinds = ["wood", "skewer", "string", "pla", "steel", "fixture"]

    def traces(s):
        out = []
        by = {k: [] for k in kinds}
        for p, T in design.parts_at(s):
            by[p.kind].append(p.mesh_at(T))
        for k in kinds:
            if not by[k]:
                continue
            m = trimesh.util.concatenate(by[k])
            from .geometry import KIND_COLORS
            r, g, b = (np.array(KIND_COLORS[k]) * 255).astype(int)
            out.append(go.Mesh3d(x=m.vertices[:, 0].round(2), y=m.vertices[:, 1].round(2), z=m.vertices[:, 2].round(2),
                                 i=m.faces[:, 0], j=m.faces[:, 1], k=m.faces[:, 2], color=f"rgb({r},{g},{b})",
                                 opacity=0.3 if k == "fixture" else 1.0, flatshading=True, name=k,
                                 lighting=dict(ambient=0.45, diffuse=0.7, specular=0.1)))
        return out

    base = traces(frames[0])
    fig = go.Figure(data=base, frames=[go.Frame(data=traces(s), name=f"{int(100 * s)} %") for s in frames])
    steps = [dict(method="animate", label=f"{int(100 * s)} %",
                  args=[[f"{int(100 * s)} %"], dict(mode="immediate", frame=dict(duration=0, redraw=True))]) for s in frames]
    fig.update_layout(title=f"D{design.id:02d} {design.title} (design model, not built) - drag to rotate, slider = opening",
                      scene=dict(aspectmode="data", xaxis_title="x (mm)", yaxis_title="y", zaxis_title="z"),
                      sliders=[dict(steps=steps, currentvalue=dict(prefix="opening: "))],
                      margin=dict(l=0, r=0, t=40, b=0))
    fig.write_html(str(path), include_plotlyjs="cdn")
