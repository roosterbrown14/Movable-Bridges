#!/usr/bin/env python3
"""Sensitivity of the predicted failure load to the three most uncertain inputs:
hot-glue lap-shear strength, skewer-pin shear strength and craft-stick strength.

Method: every failure mode in <design>/data/failure_modes.csv has a predicted
load P_i that scales linearly with its own capacity (dead load is < 1 % of the
failure load).  Scaling one material's capacities by a factor f therefore
scales the P_i of the modes governed by that material by f, and the bridge's
failure load is the new minimum.  This is exact for linear behaviour and
ignores load redistribution after a first local failure (which is
conservative for a first-failure prediction).

    python simulations/scripts/sensitivity.py
"""
import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from bridgelib.charts import SERIES, TEXT, TEXT2, style, KG  # noqa: E402

CATS = {
    "glue": ("glue",),
    "pin": ("pin", "bolt", "stub", "hinge", "latch"),
    "wood": ("buckling", "crushing", "chord ply", "plank", "box-beam", "arch", "beam bending", "web stick", "flange"),
}


def category(mode):
    m = mode.lower()
    for c in ("pin", "glue", "wood"):
        if any(k in m for k in CATS[c]):
            return c
    return "other"


def main():
    slugs = sorted(p.name for p in ROOT.iterdir() if p.is_dir() and p.name[:2].isdigit())
    f = np.linspace(0.5, 1.5, 21)
    out = {}
    fig, axes = plt.subplots(2, 5, figsize=(17, 7.4), dpi=130, sharex=True)
    for ax, slug in zip(axes.ravel(), slugs):
        rows = list(csv.DictReader(open(ROOT / slug / "data" / "failure_modes.csv")))
        P = np.array([float(r["P_fail"]) for r in rows])
        cats = np.array([category(r["mode"]) for r in rows])
        res = {}
        for k, c in enumerate(("glue", "pin", "wood")):
            curve = [float(np.min(np.where(cats == c, P * fi, P))) for fi in f]
            res[c] = curve
            ax.plot(f * 100, np.array(curve) * KG, color=SERIES[k], lw=2, label={"glue": "hot-glue shear",
                                                                               "pin": "skewer pin shear",
                                                                               "wood": "stick strength"}[c])
        out[slug] = dict(factor=f.tolist(), **res)
        ax.axvline(100, color="#bbbbbb", lw=0.8, ls="--")
        style(ax, slug.split("-", 1)[0] + " " + slug.split("-", 1)[1].replace("-", " "))
        ax.set_ylim(0, max(max(v) for v in res.values()) * KG * 1.15)
        ax.title.set_fontsize(9)
    for ax in axes[1]:
        ax.set_xlabel("material strength (% of design value)")
    for ax in axes[:, 0]:
        ax.set_ylabel("predicted failure load (kg)")
    axes[0, 0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.suptitle("Sensitivity of the predicted failure load to the uncertain strengths (estimate)", x=0.01, ha="left",
                 fontsize=13, weight="bold", color=TEXT)
    fig.tight_layout()
    (ROOT / "simulations" / "results").mkdir(parents=True, exist_ok=True)
    fig.savefig(ROOT / "charts" / "sensitivity.png", facecolor="white")
    plt.close(fig)
    (ROOT / "simulations" / "results" / "sensitivity.json").write_text(json.dumps(out, indent=1))
    with open(ROOT / "simulations" / "results" / "sensitivity_summary.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["design", "P_fail_N", "P_fail_glue_50pct_N", "P_fail_glue_150pct_N", "P_fail_pin_50pct_N",
                    "P_fail_pin_150pct_N", "P_fail_wood_75pct_N"])
        for slug, r in out.items():
            i50, i150, i75 = 0, len(f) - 1, int(np.argmin(np.abs(f - 0.75)))
            base = r["glue"][len(f) // 2]
            w.writerow([slug, round(base, 1), round(r["glue"][i50], 1), round(r["glue"][i150], 1),
                        round(r["pin"][i50], 1), round(r["pin"][i150], 1), round(r["wood"][i75], 1)])
    print("sensitivity written")


if __name__ == "__main__":
    main()
