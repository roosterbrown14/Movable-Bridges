"""Cross-design comparison: data table, ranking heat-map, metric small multiples."""
from __future__ import annotations

import csv
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from .charts import SERIES, TEXT, TEXT2, AXIS, GRID, CRIT, style

METRICS = [
    # key, label, unit, higher_is_better, getter
    ("strength", "Strength\n(failure load)", "kg", True, lambda s: s["P_fail_kg"]),
    ("efficiency", "Efficiency\n(strength / weight)", "x", True, lambda s: s["strength_to_weight"]),
    ("material", "Material use\n(bridge mass)", "g", False, lambda s: s["mass_bridge_g"]),
    ("cost", "Cost", "CAD", False, lambda s: s["cost_cad"]),
    ("complexity", "Mechanical\ncomplexity", "score", False, lambda s: s["complexity"]["score"]),
]


def ranks(vals, higher):
    order = np.argsort(-np.asarray(vals) if higher else np.asarray(vals), kind="stable")
    r = np.empty(len(vals), int)
    r[order] = np.arange(1, len(vals) + 1)
    return r


def compare(summaries, root):
    summaries = sorted(summaries, key=lambda s: s["id"])
    names = [f"D{s['id']:02d} {s['title'].split(' (')[0]}" for s in summaries]
    table = {k: np.array([g(s) for s in summaries], float) for k, _, _, _, g in METRICS}
    R = {k: ranks(table[k], hb) for k, _, _, hb, _ in METRICS}
    overall = np.mean([R[k] for k in R], axis=0)
    R_overall = ranks(overall, False)
    (root / "data").mkdir(exist_ok=True)
    (root / "charts").mkdir(exist_ok=True)
    rows = []
    for i, s in enumerate(summaries):
        rows.append(dict(design=names[i], slug=s["slug"], failure_load_N=s["P_fail_N"], failure_load_kg=s["P_fail_kg"],
                         working_load_kg=s["P_work_kg"], deflection_at_working_mm=s["defl_work_mm"],
                         governing=f"{s['governing_location']}: {s['governing_mode']}",
                         bridge_mass_g=s["mass_bridge_g"], wood_mass_g=s["mass_wood_g"], pla_g=s["pla_g"],
                         ballast_g=s["ballast_g"], strength_to_weight=s["strength_to_weight"],
                         material_utilisation=s["material_utilisation"], sticks=s["sticks"], skewers=s["skewers"],
                         string_m=s["string_m"], glue_g=s["glue_g"], cost_cad=s["cost_cad"],
                         complexity_score=s["complexity"]["score"], peak_torque_Nmm=s["torque_max_Nmm"],
                         handle_force_N=s["handle_force_N"], boat_clearance_open_mm=s["nav_clear_open_mm"],
                         **{f"rank_{k}": int(R[k][i]) for k in R}, mean_rank=round(float(overall[i]), 2),
                         overall_rank=int(R_overall[i])))
    with open(root / "data" / "comparison.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (root / "data" / "comparison.json").write_text(json.dumps(rows, indent=1))

    # ---------------- ranking heat-map
    cols = [m[1] for m in METRICS] + ["Overall\n(mean rank)"]
    keys = [m[0] for m in METRICS]
    M_r = np.c_[np.array([R[k] for k in keys]).T, R_overall]
    cmap = LinearSegmentedColormap.from_list("blue", ["#0d3d7a", "#257de0", "#a9cbf2", "#eef4fc"])
    fig, ax = plt.subplots(figsize=(11.5, 6.6), dpi=140)
    ax.imshow(M_r, cmap=cmap, vmin=1, vmax=10, aspect="auto")
    for i in range(M_r.shape[0]):
        for j in range(M_r.shape[1]):
            r = M_r[i, j]
            if j < len(keys):
                k, lab, unit, hb, g = METRICS[j]
                v = table[k][i]
                txt = f"#{r}\n{v:.1f} {unit}" if unit not in ("CAD",) else f"#{r}\n${v:.2f}"
                if k in ("material",):
                    txt = f"#{r}\n{v:.0f} g"
            else:
                txt = f"#{r}\n{overall[i]:.1f}"
            ax.text(j, i, txt, ha="center", va="center", fontsize=7.6, color="white" if r <= 4 else TEXT)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, fontsize=8.5, color=TEXT)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names, fontsize=8.5, color=TEXT)
    ax.xaxis.tick_top()
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks(np.arange(-0.5, len(cols)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(names)), minor=True)
    ax.grid(which="minor", color="white", lw=2)
    ax.tick_params(which="minor", length=0)
    ax.tick_params(length=0)
    fig.text(0.01, 0.985, "Ranking of the ten bridges (1 = best in each column)", fontsize=12, weight="bold", color=TEXT, va="top")
    fig.text(0.01, 0.945, "Strength and efficiency: higher is better. Mass, cost and complexity: lower is better. "
             "Overall = mean of the five ranks. All values are estimates (not tested).", fontsize=8.5, color=TEXT2, va="top")
    fig.subplots_adjust(left=0.27, right=0.99, top=0.84, bottom=0.02)
    fig.savefig(root / "charts" / "comparison_ranking.png", facecolor="white")
    plt.close(fig)

    # ---------------- metric small multiples
    fig, axes = plt.subplots(1, 5, figsize=(16, 5.6), dpi=130, sharey=True)
    y = np.arange(len(names))[::-1]
    for ax, (k, lab, unit, hb, g) in zip(axes, METRICS):
        v = table[k]
        best = np.argmax(v) if hb else np.argmin(v)
        colors = [SERIES[0]] * len(v)
        colors[best] = SERIES[2]
        ax.barh(y, v, height=0.6, color=colors)
        for yi, vi in zip(y, v):
            ax.text(vi + v.max() * 0.02, yi, f"{vi:.0f}" if vi >= 10 else f"{vi:.1f}", va="center", fontsize=7.5, color=TEXT)
        ax.set_xlim(0, v.max() * 1.25)
        style(ax, lab.replace("\n", " "), f"{unit}, {'higher' if hb else 'lower'} is better")
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(names, fontsize=8, color=TEXT)
    fig.suptitle("Comparison metrics (green = best in each metric; estimates)", x=0.01, ha="left", fontsize=12,
                 weight="bold", color=TEXT)
    fig.tight_layout()
    fig.savefig(root / "charts" / "comparison_metrics.png", facecolor="white")
    plt.close(fig)

    # ---------------- failure load + working load + governing mode
    fig, ax = plt.subplots(figsize=(11, 5.4), dpi=140)
    pf = np.array([s["P_fail_kg"] for s in summaries])
    pw = np.array([s["P_work_kg"] for s in summaries])
    ax.barh(y, pf, height=0.6, color=SERIES[0], label="predicted failure load")
    ax.barh(y, pw, height=0.6, color=SERIES[2], label="recommended working load (failure / 2.5)")
    for yi, s, v in zip(y, summaries, pf):
        ax.text(v + 0.6, yi, f"{v:.1f} kg   {s['governing_mode']}", va="center", fontsize=7.4, color=TEXT)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8.5, color=TEXT)
    ax.set_xlim(0, pf.max() * 2.0)
    ax.set_xlabel("midspan test load (kg)")
    style(ax, "Predicted failure and working loads (estimates, not tested)", "Text = governing failure mechanism")
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(root / "charts" / "failure_load_comparison.png", facecolor="white")
    plt.close(fig)

    # ---------------- markdown table for the docs
    md = ["| Design | Failure load | Working load | Mass | Strength/weight | Cost | Complexity | Peak torque | Overall rank |",
          "|---|---|---|---|---|---|---|---|---|"]
    for i, s in enumerate(summaries):
        md.append(f"| [{names[i]}]({s['slug']}/README.md) | {s['P_fail_kg']:.1f} kg | {s['P_work_kg']:.1f} kg | "
                  f"{s['mass_bridge_g']:.0f} g | {s['strength_to_weight']:.0f}x | ${s['cost_cad']:.2f} | "
                  f"{s['complexity']['score']:.1f} | {s['torque_max_Nmm']:.0f} N mm | **{R_overall[i]}** |")
    (root / "data" / "comparison.md").write_text("\n".join(md) + "\n")
    return rows
