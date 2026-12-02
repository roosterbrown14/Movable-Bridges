#!/usr/bin/env python3
"""Generate the wiring diagram (block level, every wire labelled) and the power /
protection schematic for the optional bridge automation.

    python electronics/make_diagrams.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent
WIRE = {"5V": "#ec4647", "GND": "#191919", "SIG": "#257de0", "MOT": "#f47230", "SW": "#008a17", "ESTOP": "#6a4ce2"}


def block(ax, x, y, w, h, title, pins=(), side="right", fc="#f4f6fa"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec="#555", lw=1.0))
    ax.text(x + w / 2, y + h + 0.12, title, ha="center", va="bottom", fontsize=9, weight="bold", color="#191919")
    pts = {}
    n = len(pins)
    for i, p in enumerate(pins):
        py = y + h - (i + 1) * h / (n + 1)
        px = x + w if side == "right" else x
        ax.plot([px], [py], "o", ms=3.5, color="#333")
        ax.text(px + (-0.08 if side == "right" else 0.08), py, p, ha="right" if side == "right" else "left",
                va="center", fontsize=7.2, color="#333")
        pts[p] = (px, py)
    return pts


def wire(ax, a, b, kind, label=None, via=None):
    xs = [a[0]] + ([v[0] for v in via] if via else []) + [b[0]]
    ys = [a[1]] + ([v[1] for v in via] if via else []) + [b[1]]
    ax.plot(xs, ys, color=WIRE[kind], lw=1.6, solid_capstyle="round")
    if label:
        ax.text((xs[-2] + xs[-1]) / 2, (ys[-2] + ys[-1]) / 2 + 0.07, label, fontsize=6.5, color=WIRE[kind], ha="center")


def wiring():
    fig, ax = plt.subplots(figsize=(16, 10), dpi=120)
    ax.set_xlim(0, 16); ax.set_ylim(0, 10); ax.axis("off")
    left_pins = ["D2 (E-stop)", "D3 (limit closed)", "D12 (limit open)", "A0 (OPEN btn)", "A1 (CLOSE btn)",
                 "A2 (red LED)", "A3 (green LED)", "A4 (buzzer)"]
    right_pins = ["5V", "GND", "D8", "D9", "D10", "D11", "D4", "D5", "D6", "D7"]
    unoL = block(ax, 6.6, 2.2, 2.4, 6.0, "Arduino Uno", left_pins, side="left")
    unoR = block(ax, 6.6, 2.2, 2.4, 6.0, "", right_pins, side="right")
    ulnA = block(ax, 11.0, 5.6, 2.0, 2.4, "ULN2003 board A", ["IN1", "IN2", "IN3", "IN4", "+ (5-12V)", "-"], side="left")
    ulnB = block(ax, 11.0, 1.4, 2.0, 2.4, "ULN2003 board B\n(D02, D07 only)", ["IN1", "IN2", "IN3", "IN4", "+ (5-12V)", "-"], side="left")
    block(ax, 14.0, 6.1, 1.5, 1.4, "28BYJ-48 A", [], fc="#fff4ec")
    block(ax, 14.0, 1.9, 1.5, 1.4, "28BYJ-48 B", [], fc="#fff4ec")
    for yy in (6.8, 2.6):
        ax.plot([13.0, 14.0], [yy, yy], lw=4, color=WIRE["MOT"])
        ax.text(13.5, yy + 0.18, "5-wire plug", fontsize=6.5, ha="center", color=WIRE["MOT"])
    for k, (pin, inp) in enumerate(zip(["D8", "D9", "D10", "D11"], ["IN1", "IN2", "IN3", "IN4"])):
        wire(ax, unoR[pin], ulnA[inp], "SIG", via=[(9.7 + 0.12 * k, unoR[pin][1]), (9.7 + 0.12 * k, ulnA[inp][1])])
    for k, (pin, inp) in enumerate(zip(["D4", "D5", "D6", "D7"], ["IN1", "IN2", "IN3", "IN4"])):
        wire(ax, unoR[pin], ulnB[inp], "SIG", via=[(10.25 + 0.12 * k, unoR[pin][1]), (10.25 + 0.12 * k, ulnB[inp][1])])
    # ground bus (bottom) and logic 5 V
    gy = 0.95
    ax.plot([0.3, 13.2], [gy, gy], color=WIRE["GND"], lw=2.0)
    ax.text(13.3, gy, "GND bus", va="center", fontsize=7.5)
    wire(ax, unoR["GND"], (9.4, gy), "GND", via=[(9.4, unoR["GND"][1])])
    for u in (ulnA, ulnB):
        wire(ax, u["-"], (10.95, gy), "GND", via=[(10.95, u["-"][1])])
    items = [("E-stop pole 1 (NC, latching mushroom)", "D2 (E-stop)", "ESTOP"), ("Limit switch CLOSED (NO)", "D3 (limit closed)", "SW"),
             ("Limit switch OPEN (NO)", "D12 (limit open)", "SW"), ("Button OPEN (NO)", "A0 (OPEN btn)", "SW"),
             ("Button CLOSE (NO)", "A1 (CLOSE btn)", "SW")]
    for i, (name, pin, kind) in enumerate(items):
        y = 8.6 - i * 0.9
        ax.add_patch(FancyBboxPatch((0.6, y - 0.25), 3.4, 0.5, boxstyle="round,pad=0.02", fc="#eef8f0", ec="#555", lw=0.8))
        ax.text(2.3, y, name, ha="center", va="center", fontsize=7.4)
        wire(ax, (4.0, y), unoL[pin], kind, via=[(4.8 + 0.12 * i, y), (4.8 + 0.12 * i, unoL[pin][1])])
        wire(ax, (0.6, y), (0.3 + 0.0, gy), "GND", via=[(0.45 - 0.0, y), (0.45, gy)])
    outs = [("Red LED + 220 R", "A2 (red LED)"), ("Green LED + 220 R", "A3 (green LED)"), ("Active buzzer 5 V", "A4 (buzzer)")]
    for i, (name, pin) in enumerate(outs):
        y = 3.7 - i * 0.8
        ax.add_patch(FancyBboxPatch((0.6, y - 0.25), 3.4, 0.5, boxstyle="round,pad=0.02", fc="#fdf2f2", ec="#555", lw=0.8))
        ax.text(2.3, y, name, ha="center", va="center", fontsize=7.4)
        wire(ax, (4.0, y), unoL[pin], "SIG", via=[(5.6 + 0.12 * i, y), (5.6 + 0.12 * i, unoL[pin][1])])
        wire(ax, (0.6, y), (0.45, gy), "GND", via=[(0.45, y)])
    ax.text(0.6, 1.25, "All switches / buttons: one leg to the pin (INPUT_PULLUP), the other to GND.  LEDs / buzzer: cathode / - to GND.",
            fontsize=7, color="#444")
    # power
    ax.add_patch(FancyBboxPatch((10.4, 8.75), 4.3, 0.95, boxstyle="round,pad=0.02", fc="#fff8e6", ec="#555"))
    ax.text(12.55, 9.22, "5 V 2 A supply -> 1 A polyfuse -> (a) Arduino 5 V pin\n"
            "                                  -> (b) E-stop pole 2 (NC) -> MOTOR 5 V", ha="center", va="center", fontsize=7.4)
    wire(ax, (11.0, 8.75), ulnA["+ (5-12V)"], "5V", via=[(10.8, 8.75), (10.8, ulnA["+ (5-12V)"][1])], label="motor 5 V")
    wire(ax, (11.0, 8.75), ulnB["+ (5-12V)"], "5V", via=[(10.7, 8.75), (10.7, ulnB["+ (5-12V)"][1])])
    wire(ax, (10.4, 9.4), unoR["5V"], "5V", via=[(9.25, 9.4), (9.25, unoR["5V"][1])], label="logic 5 V")
    for k, (lab, c) in enumerate([("5 V", "5V"), ("ground", "GND"), ("signal", "SIG"),
                                  ("switch input", "SW"), ("E-stop", "ESTOP"), ("motor cable", "MOT")]):
        ax.plot([0.6 + 2.3 * k, 1.1 + 2.3 * k], [0.4, 0.4], color=WIRE[c], lw=2.2)
        ax.text(1.18 + 2.3 * k, 0.4, lab, va="center", fontsize=7.5)
    ax.text(0.6, 9.7, "Bridge automation - wiring diagram (optional; manual crank is the default)", fontsize=13, weight="bold")
    fig.savefig(OUT / "wiring" / "wiring_diagram.png", facecolor="white")
    fig.savefig(OUT / "wiring" / "wiring_diagram.svg", facecolor="white")
    plt.close(fig)


def power():
    import schemdraw
    import schemdraw.elements as elm
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=10, unit=2.2)
        d += elm.SourceV().up().label("5 V 2 A\nsupply", loc="left")
        d += elm.Fuse().right().label("1 A polyfuse")
        d += elm.Dot()
        d.push()
        d += elm.Line().up(1.5)
        d += elm.Line().right(2.5)
        d += elm.Resistor().down().label("Arduino Uno\n~50 mA", loc="top")
        d += elm.Ground()
        d.pop()
        d += elm.Button(nc=True).right().label("E-stop pole 2\n(NC, latching)")
        d += elm.Dot()
        d.push()
        d += elm.Resistor().down().label("ULN2003 A +\n28BYJ-48 A\n~170 mA", loc="bottom")
        d += elm.Ground()
        d.pop()
        d += elm.Line().right(2.5)
        d += elm.Resistor().down().label("ULN2003 B +\n28BYJ-48 B\n~170 mA (D02, D07)", loc="bottom")
        d += elm.Ground()
        d.save(str(OUT / "schematics" / "power_distribution.svg"))
        d.save(str(OUT / "schematics" / "power_distribution.png"), dpi=150)


if __name__ == "__main__":
    (OUT / "wiring").mkdir(exist_ok=True)
    (OUT / "schematics").mkdir(exist_ok=True)
    wiring()
    power()
    print("diagrams written")
