"""Matplotlib renders: multi-view images, exploded view, assembly steps,
opening animation (GIF), cross-sections."""
from __future__ import annotations

import io

import imageio.v2 as imageio
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from .geometry import apply

TEXT = "#191919"
MUTED = "#666666"
HIGHLIGHT = (0.957, 0.447, 0.188)     # series orange, new parts in assembly steps
LIGHT = np.array([0.35, -0.55, 0.76])
LIGHT = LIGHT / np.linalg.norm(LIGHT)

VIEWS = {
    "iso": (24, -58),
    "iso_rear": (24, 122),
    "front": (0, -90),      # looking along +y: elevation (x-z)
    "top": (89.9, -90),     # plan (x-y)
    "end": (0, 0),          # looking along -x: section-like end view (y-z)
}


def explode_vector(p, center):
    if any(p.explode):
        return np.asarray(p.explode, float)
    c = apply(p.T, [p.local_mesh.center_mass])[0]
    cat = p.category
    sy = 1.0 if c[1] >= 0 else -1.0
    if cat == "deck":
        return np.array([0, 0, 70.0])
    if cat in ("chord", "web"):
        return np.array([0, sy * 55.0, 0])
    if cat == "brace":
        return np.array([0, 0, -45.0])
    if cat == "counterweight":
        return np.array([0, 0, -70.0])
    if cat == "fixture":
        return np.zeros(3)
    d = c - center
    d[2] = 0
    n = np.linalg.norm(d)
    d = d / n if n > 1e-6 else np.array([0, 1.0, 0])
    return d * 45.0 + np.array([0, sy * 50.0, 25.0])


def collect(design, s=0.0, explode=0.0, include_fixture=True, steps=None, highlight_step=None, mute_rgb=False):
    polys, cols = [], []
    center = np.mean([apply(p.T, [p.local_mesh.center_mass])[0] for p in design.parts if p.kind != "fixture"], axis=0)
    for p, T in design.parts_at(s):
        if p.kind == "fixture" and not include_fixture:
            continue
        if steps is not None and p.step > steps and p.kind != "fixture":
            continue
        m = p.mesh_at(T)
        V = m.vertices
        if explode and p.kind != "fixture":
            V = V + explode * explode_vector(p, center)
        tri = V[m.faces]
        nrm = m.face_normals
        shade = 0.42 + 0.58 * np.clip(nrm @ LIGHT, 0, 1)
        rgb = np.array(p.rgb)
        if highlight_step is not None and p.kind != "fixture":
            if p.step == highlight_step:
                rgb = np.array(HIGHLIGHT)
            else:
                rgb = 0.55 * rgb + 0.45 * np.array([0.85, 0.85, 0.85])
        c = np.clip(shade[:, None] * rgb[None, :], 0, 1)
        alpha = 0.35 if p.kind == "fixture" else 1.0
        c = np.c_[c, np.full(len(c), alpha)]
        polys.append(tri)
        cols.append(c)
    return np.concatenate(polys), np.concatenate(cols)


def _setup(ax, polys, pad=10):
    pts = polys.reshape(-1, 3)
    lo, hi = pts.min(0) - pad, pts.max(0) + pad
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
    ax.set_box_aspect(hi - lo)
    ax.set_axis_off()


def draw(ax, polys, cols, bounds=None):
    pc = Poly3DCollection(polys, facecolors=cols, edgecolors="none", linewidths=0)
    ax.add_collection3d(pc)
    _setup(ax, polys if bounds is None else bounds)


def envelope_box(ax, design, y_extent=110):
    x0, x1 = design.NAV["x"]
    z0, z1 = design.NAV["z"]
    for y in (-y_extent, y_extent):
        ax.plot([x0, x1, x1, x0, x0], [y] * 5, [z0, z0, z1, z1, z0], color=(0.93, 0.27, 0.28), lw=0.8, ls="--")
    for x in (x0, x1):
        for z in (z0, z1):
            ax.plot([x, x], [-y_extent, y_extent], [z, z], color=(0.93, 0.27, 0.28), lw=0.8, ls="--")


def render(design, path, s=0.0, view="iso", size=(9, 5.2), dpi=130, title=None, explode=0.0,
           envelope=False, include_fixture=True, steps=None, highlight_step=None, bounds_s=None):
    fig = plt.figure(figsize=size, dpi=dpi)
    ax = fig.add_subplot(111, projection="3d")
    polys, cols = collect(design, s, explode, include_fixture, steps, highlight_step)
    bounds = None
    if bounds_s is not None:
        bounds = np.concatenate([collect(design, b, explode, include_fixture)[0] for b in bounds_s])
    draw(ax, polys, cols, bounds)
    if envelope:
        envelope_box(ax, design)
    ax.view_init(*VIEWS[view] if isinstance(view, str) else view)
    if view in ("front", "top", "end"):
        ax.set_proj_type("ortho")
    if title:
        fig.text(0.02, 0.96, title, fontsize=11, color=TEXT, weight="bold", va="top")
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def animate(design, path, n=22, size=(7.2, 4.4), dpi=90, hold=6):
    """Opening + closing animation (GIF)."""
    bounds = np.concatenate([collect(design, s)[0] for s in (0.0, 0.5, 1.0)])
    ss = list(np.linspace(0, 1, n))
    seq = [0.0] * hold + ss + [1.0] * hold + ss[::-1]
    frames = []
    cache = {}
    for s in seq:
        key = round(s, 4)
        if key not in cache:
            fig = plt.figure(figsize=size, dpi=dpi)
            ax = fig.add_subplot(111, projection="3d")
            polys, cols = collect(design, s)
            draw(ax, polys, cols, bounds)
            envelope_box(ax, design)
            ax.view_init(*VIEWS["iso"])
            fig.text(0.02, 0.95, f"{design.title}", fontsize=10, weight="bold", color=TEXT, va="top")
            fig.text(0.02, 0.89, f"opening {100 * s:3.0f} %   (dashed box = boat envelope)", fontsize=8.5, color=MUTED, va="top")
            fig.subplots_adjust(0, 0, 1, 1)
            buf = io.BytesIO()
            fig.savefig(buf, format="png", facecolor="white")
            plt.close(fig)
            buf.seek(0)
            cache[key] = imageio.imread(buf)
        frames.append(cache[key])
    imageio.mimsave(path, frames, duration=0.09, loop=0)


def section(design, path, x_cut, s=0.0, title=None, normal=(1, 0, 0)):
    """Cross-section at x = x_cut: outlines of every part cut by the plane."""
    fig, ax = plt.subplots(figsize=(6, 4.6), dpi=140)
    origin = np.array([x_cut, 0, 0])
    nrm = np.array(normal, float)
    for p, T in design.parts_at(s):
        m = p.mesh_at(T)
        lo, hi = m.bounds
        if not (lo[0] - 0.01 <= x_cut <= hi[0] + 0.01):
            continue
        sec = m.section(plane_origin=origin, plane_normal=nrm)
        if sec is None:
            continue
        col = (0.6, 0.6, 0.6) if p.kind == "fixture" else p.rgb
        for pts in sec.discrete:
            ax.fill(pts[:, 1], pts[:, 2], color=col, alpha=0.35 if p.kind == "fixture" else 0.9, lw=0)
            ax.plot(pts[:, 1], pts[:, 2], color=(0.15, 0.15, 0.15), lw=0.6)
    ax.set_aspect("equal")
    ax.set_xlabel("y (mm)", color=MUTED)
    ax.set_ylabel("z (mm)", color=MUTED)
    ax.grid(color="#e6e6e6", lw=0.5)
    for sp in ax.spines.values():
        sp.set_color("#bbbbbb")
    ax.set_title(title or f"Section at x = {x_cut:.0f} mm", fontsize=10, color=TEXT, loc="left")
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
