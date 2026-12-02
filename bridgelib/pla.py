"""Parametric printed (PLA) components, built with CadQuery.

Conventions
-----------
* Every builder returns a cq.Workplane holding one solid, in millimetres.
* Rotating parts (pulleys, gears, drums, hubs) have their axis on local **Y**.
* Brackets that sit on a surface have their base at z = 0 unless stated.
* Bores for 3.0 mm skewers use materials.FIT: 3.4 mm running, 3.1 mm press.

PRINT holds per-builder print orientation / support notes, merged into the
default settings in materials.PRINT_DEFAULT by the BOM generator.
"""
from __future__ import annotations

import math

import cadquery as cq
import numpy as np

from . import materials as M

RUN = M.SKEWER_D + M.FIT["skewer_running"]     # 3.4
PRESS = M.SKEWER_D + M.FIT["skewer_press"]     # 3.1
SLOT = M.STICK_T + M.FIT["stick_slot"]         # 2.3

PRINT = {
    "pedestal": dict(orientation="top face down (flat on bed)", supports="none"),
    "bearing_block": dict(orientation="base flat on bed", supports="none (bore is a horizontal 3.4 mm hole: bridges cleanly)"),
    "hub_plate": dict(orientation="plate flat on bed, boss up", supports="none"),
    "pulley": dict(orientation="axis vertical", supports="none (groove is a 45 deg V)", infill_pct=40),
    "winch_drum": dict(orientation="axis vertical, crank arm down", supports="none", infill_pct=50),
    "winch_frame": dict(orientation="base flat", supports="none"),
    "pawl": dict(orientation="flat", supports="none", infill_pct=100),
    "spur_gear": dict(orientation="flat (axis vertical)", supports="none", infill_pct=50),
    "sector_gear": dict(orientation="flat (axis vertical)", supports="none", infill_pct=50),
    "rack": dict(orientation="back face down, teeth up", supports="none", infill_pct=40),
    "turntable_base": dict(orientation="flange down", supports="none"),
    "turntable_top": dict(orientation="gear face down", supports="none", infill_pct=35),
    "roller": dict(orientation="axis vertical", supports="none", infill_pct=50),
    "roller_bracket": dict(orientation="base flat", supports="none"),
    "cw_box": dict(orientation="open side up", supports="none", infill_pct=15),
    "latch_lever": dict(orientation="flat", supports="none", infill_pct=100),
    "latch_keeper": dict(orientation="base flat", supports="none"),
    "shear_tongue": dict(orientation="flat, tongue horizontal", supports="none", infill_pct=60),
    "shear_socket": dict(orientation="flat", supports="none", infill_pct=40),
    "hinge_knuckle": dict(orientation="plate flat", supports="none", infill_pct=50),
    "bearing_pad": dict(orientation="flat", supports="none", infill_pct=60),
    "tower_cap": dict(orientation="top face down", supports="none"),
    "tower_base": dict(orientation="base flat", supports="none"),
    "segment_girder": dict(orientation="flat (axis vertical)", supports="none", infill_pct=40),
    "tilt_hub": dict(orientation="flange flat", supports="tree supports under axle boss", infill_pct=40),
    "slider_pad": dict(orientation="flat", supports="none", infill_pct=60),
    "cleat": dict(orientation="flat", supports="none"),
    "cutting_guide": dict(orientation="base flat", supports="none"),
    "girder_spacer": dict(orientation="base flat", supports="none"),
    "drill_guide": dict(orientation="base flat", supports="none", infill_pct=40),
    "stage_collar": dict(orientation="flat", supports="none"),
    "crank": dict(orientation="arm flat, peg up", supports="none", infill_pct=60),
    "bolt_guide": dict(orientation="base flat", supports="none (bore is horizontal 3.4 mm)"),
    "tail_lock": dict(orientation="on its side (post flat on bed)", supports="none", infill_pct=40),
    "pinion_stand": dict(orientation="base flat", supports="none"),
    "tilt_hub2": dict(orientation="axle boss vertical", supports="tree supports under the sockets", infill_pct=40),
    "collar": dict(orientation="flat", supports="none", infill_pct=30),
    "lug": dict(orientation="flat", supports="none", infill_pct=60),
    "ratchet_wheel": dict(orientation="flat", supports="none", infill_pct=60),
    "hinge_knuckle2": dict(orientation="plate flat", supports="none", infill_pct=60),
}


# ------------------------------------------------------------------ helpers

def box(lx, ly, lz, x=0.0, y=0.0, z=0.0):
    return cq.Workplane("XY").box(lx, ly, lz).translate((x, y, z))


def cyl_y(r, L, x=0.0, z=0.0, y=0.0):
    return cq.Workplane("XZ").center(x, z).circle(r).extrude(L / 2, both=True).translate((0, y, 0))


def cyl_z(r, L, x=0.0, y=0.0, z0=0.0):
    return cq.Workplane("XY").center(x, y).circle(r).extrude(L).translate((0, 0, z0))


def cyl_x(r, L, y=0.0, z=0.0, x=0.0):
    return cq.Workplane("YZ").center(y, z).circle(r).extrude(L / 2, both=True).translate((x, 0, 0))


def poly_y(pts, L):
    """Polygon in the X-Z plane extruded symmetrically along Y."""
    return cq.Workplane("XZ").polyline([tuple(p) for p in pts]).close().extrude(L / 2, both=True)


# ------------------------------------------------------------------ gears

def involute_outline(module, teeth, pressure_deg=20.0, n_inv=6, backlash=0.15):
    """Closed outline (list of (x,z)) of an external involute spur gear."""
    m, z = module, teeth
    rp = m * z / 2
    rb = rp * math.cos(math.radians(pressure_deg))
    ra = rp + m
    rf = max(rp - 1.25 * m, 0.5)

    def inv(a):
        return math.tan(a) - a

    alpha_p = math.radians(pressure_deg)
    # half tooth angular thickness at pitch circle (with backlash)
    half_t = (math.pi * m / 2 - backlash) / (2 * rp)
    r_start = max(rb, rf)
    rs = np.linspace(r_start, ra, n_inv)
    flank = []
    for r in rs:
        a = math.acos(min(1.0, rb / r))
        theta = half_t + inv(alpha_p) - inv(a)   # angle from tooth centreline
        flank.append((r, theta))
    pitch = 2 * math.pi / z
    pts = []
    for k in range(z):
        c = k * pitch
        # root point before the tooth
        th_root = flank[0][1]
        pts.append((rf * math.cos(c - th_root - 0.5 * (pitch / 2 - th_root)),
                    rf * math.sin(c - th_root - 0.5 * (pitch / 2 - th_root))))
        left = [(r * math.cos(c - th), r * math.sin(c - th)) for r, th in flank]
        right = [(r * math.cos(c + th), r * math.sin(c + th)) for r, th in reversed(flank)]
        if rf < r_start:
            pts.append((rf * math.cos(c - th_root), rf * math.sin(c - th_root)))
        pts.extend(left)
        pts.extend(right)
        if rf < r_start:
            pts.append((rf * math.cos(c + th_root), rf * math.sin(c + th_root)))
    return pts


def spur_gear(module=1.5, teeth=12, thick=6.0, bore=RUN, hub_d=0.0, hub_l=0.0,
              crank_r=0.0, key_flat=False):
    g = poly_y(involute_outline(module, teeth), thick)
    if hub_d:
        g = g.union(cyl_y(hub_d / 2, hub_l, y=(thick + hub_l) / 2 - 0.01))
    if crank_r:
        arm = box(crank_r + 6, 4.0, 8, x=(crank_r + 6) / 2 - 3, y=-(thick / 2 + 2))
        peg = cyl_y(3.0, 18, x=crank_r, y=-(thick / 2 + 4 + 9))
        g = g.union(arm).union(peg)
    g = g.cut(cyl_y(bore / 2, 200))
    return g


def _pie(r, a0, a1, n=24):
    return [(0.0, 0.0)] + [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(a0, a1, n)]


def sector_gear(module=1.5, teeth_full=48, angle_deg=100.0, thick=5.0, bore=RUN,
                start_deg=-10.0):
    """Gear sector: full involute gear intersected with a pie wedge from start_deg
    (0 = +x, CCW in the X-Z plane) spanning angle_deg.  Axis on Y."""
    rp = module * teeth_full / 2
    a0, a1 = math.radians(start_deg), math.radians(start_deg + angle_deg)
    full = poly_y(involute_outline(module, teeth_full), thick)
    wedge = poly_y(_pie(rp + 2 * module, a0, a1), thick + 2)
    g = full.intersect(wedge).union(cyl_y(6, thick))
    rin = rp - 1.25 * module - 3
    rh = rin * 0.55
    for t in np.linspace(a0, a1, 4)[1:-1]:
        g = g.cut(cyl_y(rh * 0.3, 50, x=rh * math.cos(t), z=rh * math.sin(t)))
    return g.cut(cyl_y(bore / 2, 200))


def rack(module=1.5, n_teeth=20, thick=6.0, back=6.0):
    """Straight rack along +x starting at x=0, pitch line at z=0, teeth up."""
    p = math.pi * module
    ha, hf = module, 1.25 * module
    tan = math.tan(math.radians(20))
    pts = [(0, -hf - back)]
    for k in range(n_teeth):
        x0 = k * p
        # tooth centred at x0 + p/2
        c = x0 + p / 2
        half_top = p / 4 - ha * tan
        half_root = p / 4 + hf * tan
        pts += [(c - half_root, -hf), (c - half_top, ha), (c + half_top, ha), (c + half_root, -hf)]
    pts += [(n_teeth * p, -hf), (n_teeth * p, -hf - back)]
    pts = [(0, -hf)] + pts[1:]
    pts = [(0, -hf - back)] + pts
    return poly_y(pts, thick)


# ------------------------------------------------------------------ brackets

def pedestal(w=70.0, d=24.0, h=60.0, wall=2.4, top=3.0, lip=True):
    """Bearing pedestal: hollow block, top surface at z=0, base at z=-h.
    w along y (across the bridge), d along x. Optional locating lip on -x edge."""
    outer = box(d, w, h, z=-h / 2)
    inner = box(d - 2 * wall, w - 2 * wall, h - top, z=-h / 2 - top / 2 - 0.01)
    p = outer.cut(inner)
    # two internal ribs
    for yy in (-w / 6, w / 6):
        p = p.union(box(d - 2 * wall, wall, h - top, x=0, y=yy, z=-(h + top) / 2))
    if lip:
        p = p.union(box(3.0, w, 6.0, x=-d / 2 + 1.5, z=3.0))
    return p


def bearing_block(bore=RUN, h_axis=12.0, w=10.0, t=8.0, base_l=26.0, base_t=4.0):
    """Pillow block.  Base on z=0 spanning x, upright of thickness t (along y),
    bore axis along Y at height h_axis."""
    base = box(base_l, t + 6, base_t, z=base_t / 2)
    up = box(w, t, h_axis, z=h_axis / 2).union(cyl_y(w / 2, t, z=h_axis))
    gus = poly_y([(-base_l / 2 + 2, base_t), (-w / 2, base_t), (-w / 2, h_axis * 0.6)], t * 0.6)
    gus2 = poly_y([(base_l / 2 - 2, base_t), (w / 2, base_t), (w / 2, h_axis * 0.6)], t * 0.6)
    b = base.union(up).union(gus).union(gus2)
    b = b.cut(cyl_y(bore / 2, 60, z=h_axis))
    return b


def hub_plate(L=34.0, H=40.0, t=3.0, bore=RUN, boss_d=11.0, boss_l=6.0, boss_x=0.0, boss_z=0.0):
    """Plate glued to the outer face of a girder (plate in X-Z, thickness +Y from y=0)
    with a boss + bore along Y."""
    p = box(L, t, H, y=t / 2)
    if boss_l > 0:
        p = p.union(cyl_y(boss_d / 2, boss_l, x=boss_x, z=boss_z, y=t + boss_l / 2 - 0.01))
    p = p.cut(cyl_y(bore / 2, 60, x=boss_x, z=boss_z))
    return p


def pulley(d=20.0, w=6.0, bore=RUN, groove_depth=2.0):
    r = d / 2
    prof = [(bore / 2 + 0.01, -w / 2), (r, -w / 2), (r, -w / 2 + 1.0), (r - groove_depth, 0.0),
            (r, w / 2 - 1.0), (r, w / 2), (bore / 2 + 0.01, w / 2)]
    # revolve the (radius, y) profile about Y: build on XY plane then revolve about Y axis
    s = cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return s


def winch_drum(drum_d=16.0, drum_l=22.0, flange_d=28.0, ratchet_teeth=12, ratchet_d=30.0, bore=PRESS, **_):
    """Drum + flange (+y) + ratchet wheel (-y).  Axis along Y, drum centred at y=0.
    Overall y from -drum_l/2-4 to +drum_l/2+2.  The crank is a separate part outside the frame."""
    d = cyl_y(drum_d / 2, drum_l)
    d = d.union(cyl_y(flange_d / 2, 2.0, y=drum_l / 2 + 1.0))
    n = ratchet_teeth
    ro, ri = ratchet_d / 2, ratchet_d / 2 - 3.0
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        b = 2 * math.pi * (k + 1) / n
        pts += [(ri * math.cos(a), ri * math.sin(a)), (ro * math.cos(b - 0.02), ro * math.sin(b - 0.02))]
    rat = poly_y(pts, 4.0).translate((0, -drum_l / 2 - 2.0, 0))
    d = d.union(rat)
    d = d.cut(cyl_x(0.9, drum_d + 2, y=drum_l / 4))      # string anchor hole
    return d.cut(cyl_y(bore / 2, 200))


def winch_frame(gap=30.0, h_axis=22.0, cheek_t=4.0, base_l=44.0):
    """Two cheeks (normal to Y) with running bores on Y at height h_axis, joined by a base.
    Inner faces at y = +-gap/2.  A lug on the -y cheek carries the pawl pivot at
    (x=19, z=h_axis+8)."""
    W = gap + 2 * cheek_t
    f = box(base_l, W, 4.0, z=2.0)
    for s in (-1, 1):
        y = s * (gap / 2 + cheek_t / 2)
        ch = box(26, cheek_t, h_axis, z=h_axis / 2, y=y).union(cyl_y(13, cheek_t, z=h_axis, y=y))
        f = f.union(ch)
    y = -(gap / 2 + cheek_t / 2)
    f = f.union(box(14, cheek_t, 12, x=16, z=h_axis + 6, y=y)).union(cyl_y(5, cheek_t, x=19, z=h_axis + 8, y=y))
    f = f.cut(cyl_y(RUN / 2, 200, z=h_axis)).cut(cyl_y(PRESS / 2, 200, x=19, z=h_axis + 8))
    return f


def pawl(L=18.0, t=4.0):
    p = poly_y([(0, -3), (L, -1), (L, 1.5), (0, 3)], t)
    return p.union(cyl_y(3.5, t)).cut(cyl_y(1.7, 20))


def turntable_base(d=60.0, h=8.0, flange_d=80.0, flange_t=3.0, pin=PRESS):
    """Fixed race. Axis vertical (Z), base at z=0, bearing face at z=h."""
    b = cyl_z(flange_d / 2, flange_t)
    b = b.union(cyl_z(d / 2, h))
    b = b.cut(cyl_z(d / 2 - 6, h + 1, z0=flange_t))      # grease well, leaves a ring race
    b = b.union(cyl_z(5.0, h - 0.5))                      # king-pin boss (flush with the race)
    b = b.cut(cyl_z(pin / 2, 50, z0=-1))
    return b


def turntable_top(module=1.5, teeth=48, thick=5.0, saddle_w=57.0, saddle_l=40.0):
    """Rotating table: external ring gear (axis Z) with a saddle on top that
    holds both bottom chords, bottom face at z=0."""
    g = cq.Workplane("XY").polyline(involute_outline(module, teeth)).close().extrude(thick)
    g = g.union(box(saddle_l, saddle_w + 4, 6.0, z=thick + 3.0))
    g = g.cut(cyl_z(RUN / 2, 40, z0=-1))
    # chord seats: slots 8.4 mm wide (chord + both web layers) at the girder centrelines
    for s in (-1, 1):
        g = g.cut(box(saddle_l + 2, 8.4, 3.4, y=s * 24.5, z=thick + 6.0 - 1.7 + 0.01))
    # lightening
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6
        r = module * teeth / 2 * 0.62
        g = g.cut(cyl_z(module * teeth * 0.09, thick + 1, x=r * math.cos(a), y=r * math.sin(a), z0=-0.5))
    return g


def roller(d=14.0, w=6.0, flange=1.5, bore=RUN):
    r = d / 2
    prof = [(bore / 2 + 0.01, -w / 2 - 1), (r + flange, -w / 2 - 1), (r + flange, -w / 2),
            (r, -w / 2), (r, w / 2), (bore / 2 + 0.01, w / 2)]
    return cq.Workplane("XY").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))


def roller_bracket(h_axis=10.0, gap=9.0, cheek_t=3.0, base_l=24.0):
    W = gap + 2 * cheek_t
    f = box(base_l, W, 3.0, z=1.5)
    for s in (-1, 1):
        y = s * (gap / 2 + cheek_t / 2)
        f = f.union(box(12, cheek_t, h_axis, z=h_axis / 2, y=y)).union(cyl_y(6, cheek_t, z=h_axis, y=y))
    return f.cut(cyl_y(PRESS / 2, 60, z=h_axis))


def cw_box(lx=30.0, ly=24.0, lz=20.0, wall=1.6, ears=True):
    """Counterweight box for M10 nuts; open top, base at z=0.
    Two ears with skewer bores along Y for hanging / pinning."""
    b = box(lx, ly, lz, z=lz / 2).cut(box(lx - 2 * wall, ly - 2 * wall, lz, z=lz / 2 + wall))
    if ears:
        for s in (-1, 1):
            b = b.union(box(8, 3, 8, x=0, y=s * (ly / 2 + 1.5), z=lz - 4))
        b = b.cut(cyl_y(RUN / 2, ly + 20, z=lz - 4))
    return b


def latch_lever(L=40.0, w=8.0, t=4.0, bore=RUN, hook=6.0):
    p = box(L, t, w, x=L / 2).union(cyl_y(w / 2, t))
    p = p.union(box(4, t, hook, x=L - 2, z=-(w + hook) / 2 + w / 2 - hook / 2 + 2))
    p = p.union(box(8, t + 4, w, x=L * 0.55))       # thumb grip
    return p.cut(cyl_y(bore / 2, 30))


def latch_keeper(w=14.0, h=14.0, d=10.0):
    k = box(d, w, 3, z=1.5).union(box(4, w, h, x=-d / 2 + 2, z=h / 2))
    return k.cut(box(5, w - 6, 5, x=-d / 2 + 2, z=h - 4))


def shear_tongue(w=40.0, L=14.0, t=5.0, plate_h=24.0):
    """Tongue projecting along +x from a plate in the Y-Z plane at x=0 (glued to leaf tip)."""
    plate = box(3, w + 10, plate_h, x=-1.5)
    tongue = poly_y([(0, -t / 2), (L - 3, -t / 2), (L, -t / 2 + 1.5), (L, t / 2 - 1.5), (L - 3, t / 2), (0, t / 2)], w)
    return plate.union(tongue)


def shear_socket(w=40.0, L=16.0, t=5.0, plate_h=24.0, clear=0.5):
    """Socket receiving the tongue; plate at x=0, body extends to -x."""
    outer = box(L, w + 10, t + 6, x=-L / 2)
    plate = box(3, w + 10, plate_h, x=1.5)
    s = outer.union(plate)
    return s.cut(box(L + 4, w + 2 * clear, t + 2 * clear, x=-L / 2 + 1))


def hinge_knuckle(L=24.0, H=10.0, t=2.5, knuckle_d=8.0, knuckle_w=6.0, bore=RUN, side=1, plate_dz=0.0):
    """Inner knuckle: plate (X-Z, thickness along y = 0..t) glued to a chord face, barrel
    (axis Y through the origin) sitting directly on the plate face at y = t..t+knuckle_w.
    side=1: plate runs -x from the barrel; side=-1: +x.  plate_dz shifts the plate
    vertically (e.g. -H/2 keeps it entirely below a deck-level hinge axis)."""
    plate = box(L, t, H, x=-side * L / 2, y=t / 2, z=plate_dz)
    barrel = cyl_y(knuckle_d / 2, knuckle_w, y=t + knuckle_w / 2 - 0.01)
    lug = box(knuckle_d / 2 + 1, t, knuckle_d, x=0, y=t / 2)        # plate material round the barrel root
    k = plate.union(lug).union(barrel)
    return k.cut(cyl_y(bore / 2, 60))


def bearing_pad(lx=8.0, ly=12.0, lz=10.0):
    p = box(lx, ly, lz)
    return p.edges("|Y").chamfer(0.8)


def tower_cap(w=20.0, d=20.0, h=12.0, leg_inset=3.5, axle_z=6.0):
    """Cap for a 4-skewer tower; legs enter from below in 3.1 mm sockets,
    axle bore along Y through the cap at axle_z."""
    c = box(d, w, h, z=h / 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = c.cut(cyl_z(PRESS / 2, 8, x=sx * (d / 2 - leg_inset), y=sy * (w / 2 - leg_inset), z0=-0.1))
    c = c.cut(cyl_y(RUN / 2, w + 30, z=axle_z + 3)).cut(box(d - 8, w + 2, 2, z=axle_z + 3 + 6))
    return c


def tower_base(w=20.0, d=20.0, h=10.0, leg_inset=3.5, flange=34.0):
    b = box(flange, flange, 3, z=1.5).union(box(d, w, h, z=h / 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = b.cut(cyl_z(PRESS / 2, h, x=sx * (d / 2 - leg_inset), y=sy * (w / 2 - leg_inset), z0=3.0))
    return b


def segment_girder(R=55.0, angle_deg=95.0, module=2.0, thick=5.0, arm=40.0, holes=()):
    """Rolling-bascule segment: toothed arc of pitch radius ~R about the origin
    covering angles from -90-angle_deg to -90+8 deg (X-Z plane), plus an arm along
    +x that is glued to the leaf heel.  Axis (roll centre) on Y through the origin."""
    z = int(round(2 * R / module))
    rp = module * z / 2
    a_lo, a_hi = -math.pi / 2 - math.radians(angle_deg), -math.pi / 2 + math.radians(8)
    full = poly_y(involute_outline(module, z), thick)
    wedge = poly_y(_pie(rp + 2 * module, a_lo, a_hi, 30), thick + 2)
    s = full.intersect(wedge).union(box(arm, thick, 12, x=arm / 2, z=-6)).union(cyl_y(6, thick))
    rin = rp - 1.25 * module - 3
    for t in np.linspace(a_lo, a_hi, 5)[1:-1]:
        s = s.cut(cyl_y(rin * 0.2, 20, x=rin * 0.55 * math.cos(t), z=rin * 0.55 * math.sin(t)))
    for (hx, hz) in holes:
        s = s.union(cyl_y(5.0, thick, x=hx, z=hz)).cut(cyl_y(RUN / 2, 30, x=hx, z=hz))
    return s.cut(cyl_y(PRESS / 2, 30))


def tilt_hub(spine_w=24.0, spine_h=26.0, L=30.0, axle_l=16.0):
    """End hub of the tilting bridge: socket for the deck spine (along +x),
    socket for the arch foot (rising along +z) and an axle stub bore along X."""
    body = box(L, spine_w + 8, spine_h + 8, x=L / 2)
    body = body.cut(box(L, spine_w + 0.6, spine_h + 0.6, x=L / 2 + 4))
    arch = box(14, 12, 30, x=L / 2, z=spine_h / 2 + 4 + 15)
    arch = arch.cut(box(10.6, 8.6, 30, x=L / 2, z=spine_h / 2 + 4 + 19))
    boss = cyl_x(8, axle_l, x=-axle_l / 2 + 0.01)
    h = body.union(arch).union(boss)
    return h.cut(cyl_x(RUN / 2, 200))


def slider_pad(lx=16.0, ly=20.0, t=2.0, lip=2.0):
    p = box(lx, ly, t, z=t / 2).union(box(lx, 2.0, t + lip, y=ly / 2 - 1, z=(t + lip) / 2))
    return p.union(box(lx, 2.0, t + lip, y=-ly / 2 + 1, z=(t + lip) / 2))


def stage_collar(w_out=69.0, h_out=52.0, wall=3.0, L=10.0, pulley_boss=True):
    """Front collar of a telescoping stage: rectangular ring in the Y-Z plane."""
    c = box(L, w_out, h_out).cut(box(L + 1, w_out - 2 * wall, h_out - 2 * wall))
    if pulley_boss:
        c = c.union(box(L, 10, 8, z=-h_out / 2 - 4)).cut(cyl_y(RUN / 2, w_out + 40, z=-h_out / 2 - 4))
    return c


def cleat(L=24.0, w=8.0, t=3.0):
    c = box(L, w, t, z=t / 2)
    for s in (-1, 1):
        c = c.union(box(4, w, 6, x=s * (L / 2 - 4), z=t + 3)).union(box(8, w, 2, x=s * (L / 2 - 2), z=t + 6))
    return c


# ------------------------------------------------------------------ jigs

def cutting_guide(L=130.0, slot=SLOT + 8.6):
    """Mitre/length guide: channel 10.6 mm wide for a craft stick lying flat,
    with a knife slot at x=0 and stop holes every 5 mm from 20 to 110 mm."""
    g = box(L, 24, 8, x=L / 2 - 15, z=4)
    g = g.cut(box(L + 2, 10.6, 3, x=L / 2 - 15, z=8 - 1.5 + 0.01))
    g = g.cut(box(0.8, 26, 5, x=0, z=5.5 + 0.01))
    for xi in range(20, 111, 5):
        g = g.cut(cyl_z(1.6, 10, x=xi, y=8.5, z0=-1))
    # 45 and 60 degree knife slots
    for ang in (45, 30):
        g = g.cut(box(0.8, 30, 5, z=5.5 + 0.01).rotate((0, 0, 0), (0, 0, 1), ang).translate((-8, 0, 0)))
    return g


def girder_spacer(span=49.0, h=30.0, t=12.0):
    """Holds the two girders at 49 mm chord centres (57 mm out-to-out) while
    the deck planks are glued.  Slots 8.3 mm wide take a whole girder thickness."""
    w = span + 2 * 4.0 + 2 * 8.0 + 4
    s = box(t, w, h, z=h / 2)
    for sgn in (-1, 1):
        s = s.cut(box(t + 2, 8.3, h - 6, y=sgn * span / 2, z=h / 2 + 3 + 0.01))
    return s


def drill_guide(L=30.0, w=16.0, h=12.0):
    """Guide for drilling 3.2 mm holes square through PLA hubs / skewer ends."""
    g = box(L, w, h, z=h / 2)
    g = g.cut(box(L + 2, 10.4, 3, z=1.5 - 0.01))
    for x in (-8, 0, 8):
        g = g.cut(cyl_z(1.7, h + 2, x=x, z0=-1))
    return g


def crank(r=30.0, bore=PRESS, t=4.0):
    """Crank arm in the X-Z plane (thickness along Y, y=0..t) rotating about Y,
    with a handle peg extending +Y at radius r."""
    arm = box(r + 10, t, 9.0, x=(r + 10) / 2 - 5, y=t / 2)
    hub = cyl_y(6.0, t + 4, y=(t + 4) / 2)
    peg = cyl_y(3.5, 22.0, x=r, y=t + 11.0)
    return arm.union(hub).union(peg).cut(cyl_y(bore / 2, 100))


def bolt_guide(L=10.0, w=10.0, h=20.0, bore=RUN, bore_z=None):
    """Guide block for a sliding skewer lock bolt.  Base at z=0, bore along X at
    height bore_z (default h - 5)."""
    bz = h - 5.0 if bore_z is None else bore_z
    g = box(L, w, h, z=h / 2)
    return g.cut(cyl_x(bore / 2, L + 10, z=bz))



def tail_lock(h=80.0, reach=16.0, arm_t=12.0, post_w=8.0, post_t=6.0):
    """Hold-down for a bascule tail: base at z=0, post (x: post_w, y: post_t) rising to z=h,
    arm reaching -y by `reach` from the post's inner face with its underside at z=h-arm_t."""
    base = box(24, post_t + 4, 3, z=1.5)
    post = box(post_w, post_t, h, z=h / 2)
    arm = box(post_w, reach + post_t, arm_t, y=-(reach) / 2, z=h - arm_t / 2)
    gus = poly_y([(0, 0), (0, 0), (0, 0)], 1) if False else None
    return base.union(post).union(arm)


def pinion_stand(h=20.0, bore=RUN, d=10.0, base=20.0):
    """Vertical bearing sleeve: base at z=0, sleeve to z=h with a bore along Z."""
    s = box(base, base, 3, z=1.5).union(cyl_z(d / 2, h))
    return s.cut(cyl_z(bore / 2, h + 2, z0=-1))


def tilt_hub2(angle_deg=0.0, spine_w=24.0, spine_h=28.0, L=26.0, arch_w=6.0, arch_t=20.0, side=1, arch_tilt=0.0,
              foot_z=27.0):
    """Tilting-bridge end hub.  Axle bore along X through the origin.  A socket for
    the deck spine leaves toward +x*side, rotated by angle_deg about Z; a socket for
    the arch foot (arch_t along x, arch_w along y) is tilted by arch_tilt (deg, toward
    +x*side) about an axis through the foot point (x = side*L/2, z = foot_z).
    The outboard face (x = 0) is flat so a gear sector can be glued to it."""
    W = spine_w + 6
    H = spine_h + 6
    body = box(L, W, H, x=side * L / 2)
    sock = box(L, spine_w + 0.6, spine_h + 0.6, x=side * (L / 2 + 6))
    sock = sock.rotate((0, 0, 0), (0, 0, 1), angle_deg)
    body = body.union(box(L, W, H, x=side * L / 2).rotate((0, 0, 0), (0, 0, 1), angle_deg).intersect(box(2 * L, 4 * W, H, x=side * L)))
    cx = side * L / 2
    arch = box(arch_t + 5, arch_w + 5, 26, z=-12 + 13).rotate((0, 0, 0), (0, 1, 0), side * arch_tilt).translate((cx, 0, foot_z))
    arch_s = box(arch_t + 0.6, arch_w + 0.6, 30, z=-10 + 15).rotate((0, 0, 0), (0, 1, 0), side * arch_tilt).translate((cx, 0, foot_z))
    h = body.union(arch).cut(sock).cut(arch_s)
    return h.cut(cyl_x(RUN / 2, 300))


def collar(w=24.0, h=28.0, L=16.0, wall=2.4, eyelet="below"):
    """Sleeve joining two straight box-beam segments at a kink (deck spine or arch).
    Opening along X; eyelet for a hanger string 'below' (-z) or 'side' (+y)."""
    c = box(L, w + 2 * wall, h + 2 * wall).cut(box(L + 2, w + 0.6, h + 0.6))
    if eyelet == "below":
        c = c.union(box(6, 6, 6, z=-(h / 2 + wall + 3))).cut(cyl_y(1.2, 20, z=-(h / 2 + wall + 3)))
    elif eyelet == "side":
        c = c.union(box(6, 6, 6, y=(w / 2 + wall + 3))).cut(cyl_z(1.2, 20, y=(w / 2 + wall + 3), z0=-10))
    return c


def lug(L=14.0, H=14.0, t=3.0, boss_d=8.0, boss_l=6.0, bore=PRESS):
    """Small plate (X-Z, thickness +Y) with a boss + bore along Y: string anchor / pin carrier."""
    p = box(L, t, H, y=t / 2).union(cyl_y(boss_d / 2, boss_l, y=t + boss_l / 2 - 0.01))
    return p.cut(cyl_y(bore / 2, 40))


def ratchet_wheel(d=30.0, teeth=12, t=4.0, bore=PRESS, hub_d=10.0, hub_l=3.0):
    """Saw-tooth ratchet wheel, axis along Y."""
    ro, ri = d / 2, d / 2 - 3.0
    pts = []
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        b = 2 * math.pi * (k + 1) / teeth
        pts += [(ri * math.cos(a), ri * math.sin(a)), (ro * math.cos(b - 0.02), ro * math.sin(b - 0.02))]
    w = poly_y(pts, t).union(cyl_y(hub_d / 2, t + 2 * hub_l))
    return w.cut(cyl_y(bore / 2, 100))


def hinge_knuckle2(L=24.0, H=10.0, t=2.5, knuckle_d=8.0, knuckle_w=6.0, offset=8.7, bore=RUN, plate_dz=0.0):
    """Outer knuckle of an interleaved hinge.  Plate (glued to a chord face at y=0..t)
    starts just clear of the barrel and runs +x; a standoff and arm carry the barrel
    (axis Y through the origin) at y = offset .. offset+knuckle_w, outboard of the
    partner knuckle's barrel.  plate_dz shifts plate + standoff vertically."""
    c0 = knuckle_d / 2 + 0.6
    plate = box(L, t, H, x=c0 + L / 2, y=t / 2, z=plate_dz)
    stand = box(4, offset + knuckle_w - t, H, x=c0 + 2, y=t + (offset + knuckle_w - t) / 2, z=plate_dz)
    arm = box(c0 + 4, knuckle_w, 6, x=(c0 + 4) / 2, y=offset + knuckle_w / 2)
    barrel = cyl_y(knuckle_d / 2, knuckle_w, y=offset + knuckle_w / 2)
    k = plate.union(stand).union(arm).union(barrel)
    return k.cut(cyl_y(bore / 2, 80))
