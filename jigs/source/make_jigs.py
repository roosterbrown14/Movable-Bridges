#!/usr/bin/env python3
"""Printable assembly jigs shared by all bridges: STL + STEP + a preview image.

* cutting_guide  - channel for a craft stick lying flat, knife slots at 90/45/30 deg,
                   stop-pin holes every 5 mm (20-110 mm) for repeatable lengths
* girder_spacer  - holds two girders at 49 mm chord centres (57 mm deck) while the
                   deck planks are glued (print 3)
* drill_guide    - square guide for drilling 3.2 mm holes through printed hubs and
                   laminated stick beams
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import cadquery as cq  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402

from bridgelib import pla  # noqa: E402

JIGS = {"cutting_guide": dict(), "girder_spacer": dict(), "drill_guide": dict()}


def main():
    (ROOT / "jigs" / "stl").mkdir(parents=True, exist_ok=True)
    (ROOT / "jigs" / "step").mkdir(parents=True, exist_ok=True)
    fig = plt.figure(figsize=(12, 4), dpi=120)
    for k, (name, kw) in enumerate(JIGS.items()):
        wp = getattr(pla, name)(**kw)
        cq.exporters.export(wp, str(ROOT / "jigs" / "step" / f"{name}.step"))
        v, t = wp.val().tessellate(0.05, 0.3)
        m = trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(t))
        m.apply_translation([0, 0, -m.bounds[0][2]])
        m.export(ROOT / "jigs" / "stl" / f"{name}.stl")
        ax = fig.add_subplot(1, 3, k + 1, projection="3d")
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection
        L = np.array([0.35, -0.55, 0.76]); L /= np.linalg.norm(L)
        sh = 0.42 + 0.58 * np.clip(m.face_normals @ L, 0, 1)
        ax.add_collection3d(Poly3DCollection(m.vertices[m.faces], facecolors=sh[:, None] * np.array([0.15, 0.49, 0.88]),
                                             edgecolors="none"))
        lo, hi = m.bounds
        ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
        ax.set_box_aspect(hi - lo)
        ax.view_init(30, -60)
        ax.set_axis_off()
        e = m.extents
        ax.set_title(f"{name}\n{e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} mm", fontsize=9)
        print(name, "watertight", m.is_watertight, "extents", e.round(1))
    fig.tight_layout()
    fig.savefig(ROOT / "jigs" / "jigs_preview.png", facecolor="white")


if __name__ == "__main__":
    main()
