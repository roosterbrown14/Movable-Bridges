# D01 Single-leaf trunnion bascule

One rigid leaf rotates 82 deg about stub trunnions; gear-sector and crank drive.

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **397 N (40.5 kg)**, estimate, not tested |
| Recommended working load | **159 N (16.2 kg)** (failure / 2.5) |
| Midspan deflection at working load | 5.6 mm (estimate) |
| Governs | leaf girder -y diagonal 5 (x=48): hot-glue lap joint shear at web end |
| Bridge mass (excl. ballast) | 147 g (wood + skewer 81 g, PLA 53 g, glue 8 g) |
| Ballast | 0 g (0 x M10 nut) |
| Strength-to-weight | 276 x own weight |
| Peak operating torque / handle force | 35 N mm / 1.16 N |
| Boat clearance when open | 34 mm outside the 120 x 180 mm envelope |
| Estimated cost | **$3.74 CAD** |
| Materials | 72 craft sticks, 2 skewers, 3.19 m string, 9 g glue, 56 g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

A single 330 mm Warren deck-truss leaf spans the whole gap. At abutment A it hangs on two 3 mm skewer **stub trunnions** that run in printed bearing towers; at abutment B the nose rests on a printed seat. Opening rotates the leaf 82 deg about the trunnion so the whole channel is clear. This is the classic fixed-trunnion ("Chicago") bascule without a counterweight: the leaf weighs well under 100 g, so the crank force stays around 1-2 N without one.

## Opening mechanism

* A 40-tooth (module 1.5) **gear sector** is glued over the +y trunnion hub plate and turns with the leaf.
* A 12-tooth **pinion** on a skewer shaft meshes with it from behind; a separate **crank** (30 mm radius) on the outer end of the shaft turns the pinion. Ratio 40/12 = 3.33, so 273 deg of crank rotation opens the leaf 82 deg.
* A **ratchet pawl** drops into the pinion teeth and stops the leaf falling back. Lift the pawl to lower the leaf.

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

1. Flip the nose latch at abutment B up.
2. Turn the crank (about 3/4 turn). The pawl clicks over the pinion teeth.
3. To close: hold the crank, lift the pawl, and let the leaf down under control until it sits on the seat.
4. Drop the nose latch.

### Locking

**Nose latch** (printed lever on the leaf tip that hooks a keeper on pedestal B) stops the leaf bouncing or lifting under off-centre loads. **Ratchet pawl** holds it open.

### Optional Arduino automation

Optional: a 28BYJ-48 stepper can replace the crank but needs an extra 3:1 spur reduction (see the torque chart). Firmware profile `BRIDGE_ID 1`. Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

| Load | Location | Mechanism | Method |
|---|---|---|---|
| 397 N (40.5 kg) | leaf girder -y diagonal 5 (x=48) | hot-glue lap joint shear at web end | 3-D frame model |
| 398 N (40.5 kg) | leaf girder +y diagonal 14 (x=251) | hot-glue lap joint shear at web end | 3-D frame model |
| 398 N (40.6 kg) | leaf girder +y diagonal 12 (x=206) | hot-glue lap joint shear at web end | 3-D frame model |
| 405 N (41.3 kg) | trunnion stub (-y) | skewer pin shear | 3-D frame model |
| 411 N (41.9 kg) | leaf girder -y diagonal 12 (x=206) | hot-glue lap joint shear at web end | 3-D frame model |
| 415 N (42.3 kg) | leaf girder +y diagonal 5 (x=48) | hot-glue lap joint shear at web end | 3-D frame model |

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): 0.27
* Load per gram of wood: 4.9 N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: NOT enough (add the reduction described above)
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

* Standard assumptions only (see the comparative report).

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
* [1:1 girder template (PDF, 2 Letter pages)](drawings/girder_template_1to1.pdf)

## Bill of materials

Full table: [bom/bom.md](bom/bom.md) / [bom/bom.csv](bom/bom.csv).

### Printed parts

| Part | Name | Qty | Layer (mm) | Walls | Infill | Orientation | Supports | g each |
|---|---|---|---|---|---|---|---|---|
| P08 | Bearing pedestal (seat) | 1 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 16.0 |
| P02 | Trunnion hub plate | 1 | 0.2 | 3 | 25 % | plate flat on bed, boss up | none | 4.6 |
| P09 | Trunnion bearing tower | 3 | 0.2 | 3 | 25 % | base flat on bed | none (bore is a horizontal 3.4 mm hole: bridges cleanly) | 4.5 |
| P03 | Trunnion hub plate | 1 | 0.2 | 3 | 25 % | plate flat on bed, boss up | none | 4.2 |
| P01 | Gear sector 40T m1.5 (95 deg) | 1 | 0.2 | 3 | 50 % | flat (axis vertical) | none | 3.8 |
| P06 | Pinion 12T m1.5 | 1 | 0.2 | 3 | 50 % | flat (axis vertical) | none | 1.4 |
| P04 | Crank 30 mm | 1 | 0.2 | 3 | 60 % | arm flat, peg up | none | 3.0 |
| P05 | Pawl post | 1 | 0.2 | 3 | 25 % | base flat on bed | none (bore is a horizontal 3.4 mm hole: bridges cleanly) | 3.4 |
| P07 | Ratchet pawl | 1 | 0.2 | 3 | 100 % | flat | none | 0.4 |
| P10 | Lock bolt guide (fixed) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 1.6 |
| P11 | Lock bolt guide (on leaf) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 0.9 |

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
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be +-40 %.
  PLA softens above ~55 C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {'0.00': 0, '0.50': 0, '1.00': 0} overlapping part pairs,
  meshes watertight: yes, all printed parts fit 245 mm: yes.
