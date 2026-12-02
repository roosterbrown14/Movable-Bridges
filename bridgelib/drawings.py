"""2-D technical drawings generated from the 3-D model:

* general arrangement (elevation closed + open overlay, plan, end section,
  dimensions, part callouts, title block)
* printed-part sheet (two orthographic silhouettes per PLA part + extents)
* 1:1 girder templates (tiled US-Letter PDF) to glue the trusses on
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from scipy.spatial import ConvexHull

from .geometry import apply
from .charts import TEXT, TEXT2
from .rig import GAP, ABUT_TOP, WATER

DIM = "#333333"


def _proj(ax, design, s, axes, depth_axis, depth_sign=1, alpha=1.0, outline_only=False, ls="-", parts=None,
          lw=0.35, fixture=True):
    items = []
    for p, T in design.parts_at(s):
        if parts is not None and p not in parts:
            continue
        if p.kind == "fixture" and not fixture:
            continue
        m = p.mesh_at(T)
        items.append((depth_sign * m.center_mass[depth_axis], p, m))
    items.sort(key=lambda t: t[0])
    for _, p, m in items:
        V = m.vertices[:, axes]
        col = (0.88, 0.88, 0.86) if p.kind == "fixture" else p.rgb
        if not outline_only:
            tris = V[m.faces]
            for t in tris[:: max(1, len(tris) // 400)] if len(tris) > 2000 else tris:
                ax.fill(t[:, 0], t[:, 1], color=col, lw=0.15, ec=col, alpha=alpha)
        try:
            h = ConvexHull(V)
            hv = V[h.vertices]
            ax.plot(np.r_[hv[:, 0], hv[0, 0]], np.r_[hv[:, 1], hv[0, 1]], color="#2b2b2b" if not outline_only else "#888888",
                    lw=lw, ls=ls, alpha=0.9)
        except Exception:
            pass


def dim_h(ax, x0, x1, y, text, off=0, fs=7):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text((x0 + x1) / 2, y + off, text, ha="center", va="bottom", fontsize=fs, color=DIM,
            bbox=dict(fc="white", ec="none", pad=0.3))


def dim_v(ax, x, y0, y1, text, fs=7):
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color=DIM, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text(x, (y0 + y1) / 2, text, ha="center", va="center", fontsize=fs, color=DIM, rotation=90,
            bbox=dict(fc="white", ec="none", pad=0.3))


def general_arrangement(design, path, extra_dims=None):
    fig = plt.figure(figsize=(16.5, 11.0), dpi=110)    # ~A3 landscape
    gs = fig.add_gridspec(2, 3, width_ratios=[2.4, 2.4, 1.2], height_ratios=[1.25, 1.0], wspace=0.08, hspace=0.12,
                          left=0.03, right=0.98, top=0.93, bottom=0.12)
    axE = fig.add_subplot(gs[0, :2])
    axP = fig.add_subplot(gs[1, :2])
    axS = fig.add_subplot(gs[0, 2])
    axT = fig.add_subplot(gs[1, 2])
    # elevation: closed (filled) + open (outline)
    _proj(axE, design, 1.0, [0, 2], 1, -1, outline_only=True, ls="--", fixture=False)
    _proj(axE, design, 0.0, [0, 2], 1, -1)
    x0, x1 = design.NAV["x"]
    axE.add_patch(plt.Rectangle((x0, WATER), x1 - x0, design.NAV["z"][1] - WATER, fill=False, ec="#ec4647", lw=0.8, ls=":"))
    axE.text((x0 + x1) / 2, WATER + 5, "boat envelope\n120 x 180 mm", ha="center", fontsize=7, color="#c23a3b")
    axE.axhline(WATER, color="#257de0", lw=0.6, alpha=0.5)
    axE.set_aspect("equal")
    axE.set_title("ELEVATION (closed = solid, open = dashed outline)", loc="left", fontsize=9, color=TEXT)
    # common dimensions
    lo = np.min([p.mesh.bounds[0] for p in design.parts if p.kind != "fixture"], axis=0)
    hi = np.max([p.mesh.bounds[1] for p in design.parts if p.kind != "fixture"], axis=0)
    dim_h(axE, 0, GAP, ABUT_TOP - 18, "clear span 250", fs=8)
    dim_h(axE, lo[0], hi[0], hi[2] + 14, f"overall {hi[0] - lo[0]:.0f}", fs=8)
    for (kind, *a) in (extra_dims or []):
        (dim_h if kind == "h" else dim_v)(axE, *a)
    axE.axis("off")
    # plan
    _proj(axP, design, 0.0, [0, 1], 2, 1)
    axP.set_aspect("equal")
    axP.set_title("PLAN (closed)", loc="left", fontsize=9, color=TEXT)
    dim_v(axP, lo[0] - 12, -28.5, 28.5, "deck 57")
    axP.axis("off")
    # end section at midspan (closed)
    origin = np.array([GAP / 2, 0, 0])
    for p, T in design.parts_at(0.0):
        m = p.mesh_at(T)
        b = m.bounds
        if not (b[0][0] <= GAP / 2 <= b[1][0]) or p.kind == "fixture":
            continue
        sec = m.section(plane_origin=origin, plane_normal=[1, 0, 0])
        if sec is None:
            continue
        for d in sec.discrete:
            axS.fill(d[:, 1], d[:, 2], color=p.rgb, lw=0.3, ec="#222222")
    axS.set_aspect("equal")
    axS.set_title("SECTION A-A at midspan", loc="left", fontsize=9, color=TEXT)
    axS.axis("off")
    # callouts on the elevation: one per PLA/mechanism part id
    seen = []
    for p in design.parts:
        if p.kind in ("pla", "steel") and p.pid not in [q.pid for q in seen]:
            seen.append(p)
    seen = seen[:14]
    for k, p in enumerate(seen):
        c = apply(p.T, [p.local_mesh.center_mass])[0]
        tx = lo[0] + (k + 0.5) * (hi[0] - lo[0]) / max(len(seen), 1)
        ty = WATER - 22
        axE.annotate(p.pid, (c[0], c[2]), (tx, ty), fontsize=7, color=TEXT, ha="center",
                     arrowprops=dict(arrowstyle="-", color="#888888", lw=0.5),
                     bbox=dict(boxstyle="circle,pad=0.25", fc="white", ec="#555555", lw=0.6))
    # parts key + title block
    axT.axis("off")
    lines = [f"{p.pid}  {p.desc}" for p in seen]
    wood = sorted({(p.pid, p.desc) for p in design.parts if p.kind in ("wood", "skewer")})[:10]
    axT.text(0, 1, "PRINTED / HARDWARE PARTS", fontsize=8, weight="bold", color=TEXT, va="top")
    axT.text(0, 0.95, "\n".join(lines), fontsize=7, color=TEXT, va="top", family="monospace")
    axT.text(0, 0.42, "WOOD (cut, not printed)", fontsize=8, weight="bold", color=TEXT, va="top")
    axT.text(0, 0.37, "\n".join(f"{a}  {b}" for a, b in wood), fontsize=7, color=TEXT, va="top", family="monospace")
    fig.text(0.03, 0.965, f"D{design.id:02d}  {design.title.upper()}  -  GENERAL ARRANGEMENT", fontsize=14,
             weight="bold", color=TEXT)
    fig.text(0.03, 0.045, "Units: mm.  Not to scale (scale bar on the 1:1 templates).  Generated from cad/source/design.py; "
             "all dimensions follow the parametric model.  Colours: tan = craft stick, brown = skewer, "
             "blue = PLA, grey = steel ballast / test abutments.", fontsize=8, color=TEXT2)
    fig.text(0.98, 0.045, "Movable-Bridges  |  sheet 1/1  |  rev A", ha="right", fontsize=8, color=TEXT2)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def pla_sheet(design, path):
    uniq = []
    for p in design.parts:
        if p.kind == "pla" and p.pid not in [q.pid for q in uniq]:
            uniq.append(p)
    if not uniq:
        return False
    n = len(uniq)
    cols = 4
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols * 2, figsize=(16, 2.6 * rows + 0.8), dpi=110)
    axes = np.atleast_2d(axes)
    for k in range(rows * cols):
        a1, a2 = axes[k // cols, 2 * (k % cols)], axes[k // cols, 2 * (k % cols) + 1]
        a1.axis("off"); a2.axis("off")
        if k >= n:
            continue
        p = uniq[k]
        m = p.local_mesh
        for ax, ix, iy, lab in ((a1, 0, 2, "front (X-Z)"), (a2, 0, 1, "top (X-Y)")):
            V = m.vertices[:, [ix, iy]]
            for t in V[m.faces]:
                ax.fill(t[:, 0], t[:, 1], color=p.rgb, lw=0.1, ec=p.rgb)
            ax.set_aspect("equal")
            lo, hi = V.min(0), V.max(0)
            ax.set_xlim(lo[0] - 6, hi[0] + 6); ax.set_ylim(lo[1] - 9, hi[1] + 6)
            ax.text(lo[0], lo[1] - 7, f"{hi[0] - lo[0]:.1f} x {hi[1] - lo[1]:.1f}", fontsize=6.5, color=TEXT2)
            ax.set_title(f"{p.pid} {lab}" if ax is a1 else lab, fontsize=7.5, color=TEXT, loc="left")
        ext = np.sort(m.extents)[::-1]
        a1.text(0.0, -0.18, f"{p.desc}; bbox {ext[0]:.0f}x{ext[1]:.0f}x{ext[2]:.0f} mm", transform=a1.transAxes,
                fontsize=6.5, color=TEXT2)
    fig.suptitle(f"D{design.id:02d} {design.title}: printed parts (PLA), dimensions in mm", x=0.01, ha="left",
                 fontsize=12, weight="bold", color=TEXT)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    return True


LETTER = (215.9, 279.4)


def templates_pdf(design, path, girder_parts, title, axes=(0, 2)):
    """Tile a 1:1 elevation of one girder (wood pieces only) across US-Letter
    landscape pages with 15 mm margins and alignment marks."""
    pw, ph = LETTER[1], LETTER[0]
    margin = 15.0
    ax0, ax1 = axes
    V = np.vstack([p.mesh.vertices for p in girder_parts])
    xmin, xmax = V[:, ax0].min() - 10, V[:, ax0].max() + 10
    zmin, zmax = V[:, ax1].min() - 10, V[:, ax1].max() + 10
    uw, uh = pw - 2 * margin, ph - 2 * margin
    nx = int(np.ceil((xmax - xmin) / (uw - 10)))
    nz = int(np.ceil((zmax - zmin) / (uh - 10)))
    with PdfPages(path) as pdf:
        for iz in range(nz):
            for ix in range(nx):
                fig = plt.figure(figsize=(pw / 25.4, ph / 25.4))
                ax = fig.add_axes([margin / pw, margin / ph, uw / pw, uh / ph])
                x0 = xmin + ix * (uw - 10)
                z0 = zmin + iz * (uh - 10)
                for p in girder_parts:
                    m = p.mesh
                    pts = m.vertices[:, [ax0, ax1]]
                    try:
                        h = ConvexHull(pts)
                        hv = pts[h.vertices]
                        ax.fill(hv[:, 0], hv[:, 1], fc=(0.95, 0.9, 0.8) if p.category == "chord" else (0.98, 0.95, 0.88),
                                ec="black", lw=0.5)
                        if p.category in ("chord", "web", "spine", "flange"):
                            c = pts.mean(0)
                            ax.text(c[0], c[1], p.pid, fontsize=5, ha="center", va="center")
                    except Exception:
                        pass
                ax.set_xlim(x0, x0 + uw)
                ax.set_ylim(z0, z0 + uh)
                ax.set_aspect("equal")
                ax.axis("off")
                # alignment marks and scale check
                for (mx, mz) in ((x0 + 5, z0 + 5), (x0 + uw - 5, z0 + 5), (x0 + 5, z0 + uh - 5), (x0 + uw - 5, z0 + uh - 5)):
                    ax.plot([mx - 4, mx + 4], [mz, mz], color="black", lw=0.4)
                    ax.plot([mx, mx], [mz - 4, mz + 4], color="black", lw=0.4)
                ax.plot([x0 + 20, x0 + 120], [z0 + 8, z0 + 8], color="black", lw=1.2)
                ax.text(x0 + 70, z0 + 10, "100 mm - check this with a ruler (print at 100 %, no fit-to-page)",
                        fontsize=5.5, ha="center")
                fig.text(0.02, 0.97, f"{title}  page {iz * nx + ix + 1}/{nx * nz}  (overlap 10 mm, match the crosses)",
                         fontsize=7)
                pdf.savefig(fig)
                plt.close(fig)
    return nx * nz
