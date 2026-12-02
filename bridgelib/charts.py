"""Matplotlib charts (palette: validated reference categorical palette,
light mode; text in neutral inks, thin marks, recessive grid)."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import materials as M

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, TEXT2, GRID, AXIS = "#191919", "#666666", "#e9e9e9", "#bdbdbd"
CRIT = "#d03238"
KG = 1 / (M.G * 1000)        # N -> kg


def style(ax, title=None, sub=None):
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for k, sp in ax.spines.items():
        if k in ("top", "right"):
            sp.set_visible(False)
        else:
            sp.set_color(AXIS)
    ax.tick_params(colors=TEXT2, labelsize=8.5)
    ax.xaxis.label.set_color(TEXT2)
    ax.yaxis.label.set_color(TEXT2)
    if title:
        ax.set_title(title, loc="left", fontsize=11, color=TEXT, weight="bold", pad=16 if sub else 8)
    if sub:
        ax.text(0, 1.015, sub, transform=ax.transAxes, fontsize=8.5, color=TEXT2, va="bottom")


def load_deflection(design, path):
    r = design.results
    P = r["Ps"]
    D = r["D"]
    Pf, Pw = r["P_fail"], r["P_work"]
    mask = P <= Pf * 1.0001
    Pm = np.r_[P[mask], Pf]
    Dm = np.r_[D[mask], np.interp(Pf, P, D)]
    soft = r["band"]["soft"][1] - r["band"]["soft"][0]
    stiff = r["band"]["stiff"][1] - r["band"]["stiff"][0]
    k_mid = Dm[-1] / Pf if Pf else 0
    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=140)
    ax.fill_between(np.r_[0, Pf] * KG, [0, stiff], [0, soft], color=SERIES[0], alpha=0.13, lw=0,
                    label="stiffness uncertainty (E, glue slip)")
    ax.plot(Pm * KG, Dm, color=SERIES[0], lw=2, label="3-D frame model (estimate)")
    ax.axvline(Pw * KG, color=SERIES[2], lw=1.2, ls="--")
    ax.text(Pw * KG, ax.get_ylim()[1] * 0.04 if ax.get_ylim()[1] else 0.2, f"  working load {Pw * KG:.1f} kg",
            color=TEXT, fontsize=8.5, rotation=90, va="bottom", ha="right")
    ax.plot([Pf * KG], [Dm[-1]], marker="X", ms=9, color=CRIT, mec="white", mew=1.2)
    ax.annotate(f"estimated failure\n{Pf * KG:.1f} kg ({Pf:.0f} N)", (Pf * KG, Dm[-1]), xytext=(-12, 10),
                textcoords="offset points", ha="right", fontsize=8.5, color=TEXT)
    ax.set_xlabel("midspan test load (kg)")
    ax.set_ylabel("midspan deflection (mm)")
    style(ax, f"D{design.id:02d} {design.title}: load vs deflection",
          "ESTIMATE, not tested. 3-D frame model with glue-joint compliance; ends at first predicted failure.")
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.set_xlim(0, Pf * KG * 1.08)
    ax.set_ylim(0, max(soft, Dm[-1]) * 1.15)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def failure_modes(design, path, n=10):
    r = design.results
    # one entry per distinct (location, mode), keep the lowest load
    seen, rows = set(), []
    for m in r["modes"]:
        key = (m["location"].split(" (x=")[0], m["mode"])
        if key in seen:
            continue
        seen.add(key)
        rows.append(m)
        if len(rows) >= n:
            break
    rows = rows[::-1]
    fig, ax = plt.subplots(figsize=(7.6, 0.42 * len(rows) + 1.5), dpi=140)
    y = np.arange(len(rows))
    vals = np.array([m["P_fail"] for m in rows]) * KG
    colors = [CRIT if i == len(rows) - 1 else SERIES[0] for i in range(len(rows))]
    ax.barh(y, vals, height=0.55, color=colors)
    for i, m in enumerate(rows):
        ax.text(vals[i] + vals.max() * 0.01, i, f"{vals[i]:.1f} kg", va="center", fontsize=8, color=TEXT)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{m['location']}\n{m['mode']}" for m in rows], fontsize=7.5, color=TEXT)
    ax.axvline(r["P_work"] * KG, color=SERIES[2], lw=1.2, ls="--")
    ax.text(r["P_work"] * KG, len(rows) - 0.4, " working load", color=TEXT2, fontsize=8, va="bottom")
    ax.set_xlabel("predicted load at failure of this component (kg, estimate)")
    style(ax, f"D{design.id:02d}: predicted failure loads by component",
          "Lowest bar (red) governs. Estimates until physically validated.")
    ax.set_xlim(0, vals.max() * 1.18)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


MOTOR_TORQUE = 30.0     # N*mm, 28BYJ-48 (5 V) usable output torque at low speed, derated


def opening_torque(design, path):
    t = design.torque
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=140)
    s = t["s"] * 100
    ax.plot(s, t["T_open"], color=SERIES[0], lw=2, label="opening (incl. friction)")
    ax.plot(s, t["T_close"], color=SERIES[1], lw=2, label="closing (incl. friction)")
    ax.axhline(0, color=AXIS, lw=0.8)
    ax.axhline(MOTOR_TORQUE, color=SERIES[2], lw=1.2, ls="--")
    ax.axhline(-MOTOR_TORQUE, color=SERIES[2], lw=1.2, ls="--")
    ax.text(1, MOTOR_TORQUE, " 28BYJ-48 stepper, direct drive", color=TEXT2, fontsize=8, va="bottom")
    ax.set_xlabel("opening (%)")
    ax.set_ylabel(f"torque at the crank / drive shaft (N mm)")
    style(ax, f"D{design.id:02d}: operating torque",
          f"Energy method (d potential / d crank angle) + {design.mech.friction * 100:.0f} % friction. "
          f"Peak {t['T_max']:.0f} N mm = {t['F_handle']:.2f} N at a {design.mech.crank_r:.0f} mm handle.")
    ax.legend(frameon=False, fontsize=8.5, loc="best")
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
