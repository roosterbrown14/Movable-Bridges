# D05 Retractable sliding bridge

The whole span rolls straight back 270 mm onto the land on printed rollers (rack and pinion).

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **398 N (40.5 kg)**, estimate, not tested |
| Recommended working load | **159 N (16.2 kg)** (failure / 2.5) |
| Midspan deflection at working load | 5.8 mm (estimate) |
| Governs | span girder -y diagonal 16 (x=28): hot-glue lap joint shear at web end |
| Bridge mass (excl. ballast) | 273 g (wood + skewer 151 g, PLA 100 g, glue 16 g) |
| Ballast | 21 g (2 x M10 nut) |
| Strength-to-weight | 149 x own weight |
| Peak operating torque / handle force | 1 N·mm / 0.04 N |
| Boat clearance when open | 62 mm outside the 120 × 180 mm envelope |
| Estimated cost | **$7.10 CAD** |
| Materials | 126 craft sticks, 4 skewers, 4.89 m string, 16 g glue, 105 g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

A **retractable** (thrust) bridge does not lift or turn: the span runs back horizontally onto land, like a drawer. The 604 mm deck truss rests on printed rollers along abutment A and on a seat at B. To open, it rolls back 270 mm until its nose is behind the abutment face. A ballast box in the tail keeps the centre of gravity behind the front roller while the nose cantilevers out over the water. The opening uses no lifting energy at all; the cost is a long approach and seven roller stations on land.

## Opening mechanism

* **Rollers:** 14 mm printed flanged rollers on skewer axles in printed brackets. The bottom chords and web edges roll on them; an inner flange keeps the girder in line. The bottom bracing sits *on top* of the bottom chords so nothing hangs below them.
* **Drive:** three printed rack segments (module 1.5) glued along the outer face of the +y girder, a 12-tooth pinion on a crank shaft. 270 mm of travel is about 4.8 crank turns.
* **Ballast:** 2 M10 nuts in a box at the tail.

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

1. Pull the nose lock bolt back into the guide on pedestal B.
2. Crank clockwise about 4.8 turns until the nose is behind the abutment face.
3. Crank back to close; push the nose bolt in.

### Locking

**Nose bolt lock** at abutment B holds the span closed. The rack and pinion holds it at any position because there is no gravity load along the travel.

### Optional Arduino automation

Optional: 28BYJ-48 on the pinion shaft (very low torque, but about 2.3 min per opening at 15 rpm). Firmware profile `BRIDGE_ID 5`. Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

| Load | Location | Mechanism | Method |
|---|---|---|---|
| 398 N (40.5 kg) | span girder -y diagonal 16 (x=28) | hot-glue lap joint shear at web end | 3-D frame model |
| 405 N (41.3 kg) | span girder -y diagonal 23 (x=200) | hot-glue lap joint shear at web end | 3-D frame model |
| 406 N (41.4 kg) | span girder +y diagonal 25 (x=250) | hot-glue lap joint shear at web end | 3-D frame model |
| 406 N (41.4 kg) | span girder +y diagonal 23 (x=200) | hot-glue lap joint shear at web end | 3-D frame model |
| 414 N (42.2 kg) | span girder -y diagonal 25 (x=250) | hot-glue lap joint shear at web end | 3-D frame model |
| 418 N (42.6 kg) | span girder +y diagonal 16 (x=28) | hot-glue lap joint shear at web end | 3-D frame model |

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): 0.14
* Load per gram of wood: 2.6 N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: enough
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

* Rolling resistance coefficient 0.04 (PLA rollers on wood edges, including axle friction).
* Closed, every roller station that touches the span carries load (compression-only supports, solved iteratively).
* While retracting, the nose is a cantilever under its own weight only; stability is kept by the tail ballast (checked in the report).

## CAD

| File | Content |
|---|---|
| [`cad/source/design.py`](cad/source/design.py) | Parametric source (CadQuery + shared `bridgelib`) |
| [`cad/stl/`](cad/stl/) | 30 individual part models ([index](cad/stl/index.csv): printable = PLA only) |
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
| P06 | Bearing pedestal (seat) | 1 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 16.0 |
| P08 | Roller bracket | 14 | 0.2 | 3 | 25 % | base flat | none | 2.5 |
| P07 | Flanged roller 14 mm | 14 | 0.2 | 3 | 50 % | axis vertical | none | 1.4 |
| P01 | Rack segment 20T m1.5 | 3 | 0.2 | 3 | 40 % | back face down, teeth up | none | 4.6 |
| P03 | Pinion 12T m1.5 | 1 | 0.2 | 3 | 50 % | flat (axis vertical) | none | 1.6 |
| P04 | Pinion bearing tower | 1 | 0.2 | 3 | 25 % | base flat on bed | none (bore is a horizontal 3.4 mm hole: bridges cleanly) | 3.9 |
| P02 | Crank 30 mm | 1 | 0.2 | 3 | 60 % | arm flat, peg up | none | 3.0 |
| P05 | Counterweight box (2 x M10 nuts) | 1 | 0.2 | 3 | 15 % | open side up | none | 4.3 |
| P09 | Lock bolt guide (fixed) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 1.6 |
| P10 | Lock bolt guide (on leaf) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 0.9 |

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
  working load (16.2 kg) unless you are deliberately testing to failure behind a shield.
* Safety: [docs/safety.md](../docs/safety.md) (hot glue burns, knife cuts, pinch points at hinges and gears,
  falling ballast).
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be ±40 %.
  PLA softens above about 55 °C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {'0.00': 0, '0.50': 0, '1.00': 0} overlapping part pairs,
  meshes watertight: yes, all printed parts fit 245 mm: yes.
