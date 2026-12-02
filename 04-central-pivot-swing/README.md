# D04 Centre-pivot swing bridge

A balanced 604 mm span turns 90 deg in plan on a printed geared turntable.

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **387 N (39.5 kg)**, estimate, not tested |
| Recommended working load | **155 N (15.8 kg)** (failure / 2.5) |
| Midspan deflection at working load | 5.8 mm (estimate) |
| Governs | span girder -y diagonal 16 (x=23): hot-glue lap joint shear at web end |
| Bridge mass (excl. ballast) | 260 g (wood + skewer 152 g, PLA 85 g, glue 16 g) |
| Ballast | 0 g (0 x M10 nut) |
| Strength-to-weight | 152 x own weight |
| Peak operating torque / handle force | 2 N mm / 0.08 N |
| Boat clearance when open | 63 mm outside the 120 x 180 mm envelope |
| Estimated cost | **$6.28 CAD** |
| Materials | 129 craft sticks, 3 skewers, 5.36 m string, 16 g glue, 89 g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

The span is pivoted at its **centre**, so the two arms balance and the turning effort is only bearing friction. To keep the 250 mm channel completely free of piers, the pivot stands on abutment A, 40 mm back from the face. The second arm swings over the land. When closed the span is a **two-span continuous beam**: lock at the land end, turntable saddle at the pivot, seat at abutment B. A load in the channel tries to lift the land end, so the land-end lock is a structural tie, not just a latch. This is the only design whose opening works by rotation in plan.

## Opening mechanism

* **Turntable:** a fixed printed race (greased ring, 60 mm) with a skewer king-pin; the rotating table is a 48-tooth module-1.5 ring gear with a saddle that holds both bottom chords.
* **Drive:** a 12-tooth pinion on a vertical skewer shaft, crank on top above deck level. 4:1, so one crank turn swings the span 90 deg.
* The pinion stands in the one quadrant the span never sweeps through.

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

1. Pull both lock bolts (land end and abutment B) back into their fixed guides.
2. Turn the crank one full turn anticlockwise (seen from above); the span swings 90 deg.
3. Reverse to close, then push both bolts in.

### Locking

Two sliding **bolt locks**. The land-end bolt is a structural tie: under a channel load it resists the uplift of the land arm, and its shear capacity is checked in the analysis. The B-end bolt stops the span swinging and centres it on the seat.

### Optional Arduino automation

Optional: 28BYJ-48 driving the pinion shaft directly (needs very little torque). Firmware profile `BRIDGE_ID 4`. Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

| Load | Location | Mechanism | Method |
|---|---|---|---|
| 387 N (39.5 kg) | span girder -y diagonal 16 (x=23) | hot-glue lap joint shear at web end | 3-D frame model |
| 402 N (40.9 kg) | span girder +y diagonal 16 (x=23) | hot-glue lap joint shear at web end | 3-D frame model |
| 407 N (41.5 kg) | span girder +y diagonal 25 (x=249) | hot-glue lap joint shear at web end | 3-D frame model |
| 409 N (41.7 kg) | span girder +y diagonal 23 (x=199) | hot-glue lap joint shear at web end | 3-D frame model |
| 417 N (42.5 kg) | span girder -y diagonal 23 (x=199) | hot-glue lap joint shear at web end | 3-D frame model |
| 426 N (43.4 kg) | span girder -y diagonal 25 (x=249) | hot-glue lap joint shear at web end | 3-D frame model |

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): 0.14
* Load per gram of wood: 2.5 N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: enough
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

* Abutment A is long enough (420 mm) for the land arm and the land-end pedestal; the arms overhang the sides of the test blocks when open.
* Turntable friction coefficient 0.15 (greased PLA on PLA) at a 27 mm mean race radius.
* Open, each arm is a 300 mm cantilever under its own weight only. Nobody walks on an open swing bridge, so that case is not analysed for live load.

## CAD

| File | Content |
|---|---|
| [`cad/source/design.py`](cad/source/design.py) | Parametric source (CadQuery + shared `bridgelib`) |
| [`cad/stl/`](cad/stl/) | 27 individual part models ([index](cad/stl/index.csv): printable = PLA only) |
| [`cad/step/`](cad/step/) | STEP for every printed part + `assembly_closed.step` |
| [`cad/assemblies/`](cad/assemblies/) | Assembled closed / open / closed-with-test-rig STL |
| [`cad/exploded/exploded.stl`](cad/exploded/exploded.stl) | Exploded assembly |
| [`cad/viewer.html`](cad/viewer.html) | Interactive 3-D viewer with an opening slider (download and open in a browser) |

Wood and skewer models are **construction-material references, not printable parts**.

![exploded](renders/exploded.png)

| Plan | Midspan section |
|---|---|
| ![](renders/top_closed.png) | ![](renders/section_midspan.png) |

## Drawings

* [General arrangement](drawings/general_arrangement.png) (elevation closed/open, plan, section, callouts)
* [Printed parts sheet](drawings/printed_parts.png)
* [Cutting diagram](drawings/cutting_diagram.png) and [cutting list](bom/cutting_list.csv)
* [1:1 girder template (PDF, 3 Letter pages)](drawings/girder_template_1to1.pdf)

## Bill of materials

Full table: [bom/bom.md](bom/bom.md) / [bom/bom.csv](bom/bom.csv).

### Printed parts

| Part | Name | Qty | Layer (mm) | Walls | Infill | Orientation | Supports | g each |
|---|---|---|---|---|---|---|---|---|
| P06 | Bearing pedestal (seat) | 2 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 16.0 |
| P05 | Turntable fixed race | 1 | 0.2 | 3 | 25 % | flange down | none | 15.2 |
| P01 | Turntable ring gear 48T + saddle | 1 | 0.2 | 3 | 35 % | gear face down | none | 26.5 |
| P04 | Pinion shaft stand | 1 | 0.2 | 3 | 25 % | base flat | none | 1.6 |
| P03 | Pinion 12T m1.5 | 1 | 0.2 | 3 | 50 % | flat (axis vertical) | none | 1.4 |
| P02 | Crank 30 mm | 1 | 0.2 | 3 | 60 % | arm flat, peg up | none | 3.0 |
| P07 | Lock bolt guide (fixed) | 2 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 1.6 |
| P08 | Lock bolt guide (on leaf) | 2 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 0.9 |

## Assembly

General gluing and string technique: [docs/assembly-guide.md](../docs/assembly-guide.md).

### Step 1: Build the two girders

Print the 1:1 girder template (`drawings/girder_template_1to1.pdf`, 100 % scale, check the 100 mm bar) and tape baking paper over it. Lay the inner chord ply sticks on the lines (butt joints where the template shows them), glue the outer ply on top so its joints are staggered half a stick away, then glue the web sticks: every second web goes on the other face (the template labels each piece with its part id). Make the second girder as a mirror image. Let each joint cool 30 s before moving it.

![step 1](renders/assembly_step_1.png)

### Step 2: Join the girders: deck and bracing

Stand both girders upside-down in the printed `girder_spacer` jigs (49 mm chord centres, 57 mm out-to-out). Glue the deck planks across the top chords, square, edge to edge. Turn the span over. Glue a skewer strut under every bottom node, then tie the string X-bracing between bottom nodes and the sway-frame strings between top and bottom nodes: clove hitch round the chord, pull snug (not tight), dab of glue.

![step 2](renders/assembly_step_2.png)

### Step 3: Fit the printed parts that move with the span

Glue the printed hubs / plates / gear parts to the span. Use a generous bead, press for 20 s, and check with the drill guide that every bore lines up with its partner before the glue sets.

![step 3](renders/assembly_step_3.png)

### Step 4: Build the drive

Assemble the crank, gears, winch or pulleys on their skewer shafts. Shafts are a press fit (3.1 mm) in the part that turns with them and a running fit (3.4 mm) in the bearings; a smear of petroleum jelly on every running bore.

![step 4](renders/assembly_step_4.png)

### Step 5: Set up the supports on the test abutments

Place the pedestals / towers / rails on the abutment blocks at the positions on the general arrangement drawing (gap 250 mm). Fix them with hot glue or double-sided tape so they can be removed later.

![step 5](renders/assembly_step_5.png)

### Step 6: Install the span, locks and ballast; adjust

Lower the span into place, fit the axles / pins, add ballast nuts if the design has a counterweight, fit the lock. Operate the bridge slowly through its full travel twice by hand and watch for rubbing.

![step 6](renders/assembly_step_6.png)


## Testing, safety, limitations

* Load test procedure: [docs/testing-guide.md](../docs/testing-guide.md). Load in 0.5 kg steps, never above the
  working load (15.8 kg) unless you are deliberately testing to failure behind a shield.
* Safety: [docs/safety.md](../docs/safety.md) (hot glue burns, knife cuts, pinch points at hinges and gears,
  falling ballast).
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be +-40 %.
  PLA softens above ~55 C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {'0.00': 0, '0.50': 0, '1.00': 0} overlapping part pairs,
  meshes watertight: yes, all printed parts fit 245 mm: yes.
