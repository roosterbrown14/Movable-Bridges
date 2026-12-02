# D06 Rolling bascule (Scherzer)

The leaf rolls back on toothed segments as it rises 80 deg; no fixed hinge.

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **386 N (39.4 kg)**, estimate, not tested |
| Recommended working load | **154 N (15.8 kg)** (failure / 2.5) |
| Midspan deflection at working load | 5.3 mm (estimate) |
| Governs | leaf girder +y diagonal 13 (x=249): hot-glue lap joint shear at web end |
| Bridge mass (excl. ballast) | 194 g (wood + skewer 79 g, PLA 101 g, glue 9 g) |
| Ballast | 62 g (6 x M10 nut) |
| Strength-to-weight | 203 x own weight |
| Peak operating torque / handle force | 15 N mm / 0.49 N |
| Boat clearance when open | 63 mm outside the 120 x 180 mm envelope |
| Estimated cost | **$6.50 CAD** |
| Materials | 68 craft sticks, 3 skewers, 3.81 m string, 9 g glue, 106 g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

In a **rolling bascule** the leaf has no trunnion. Its heel is shaped as a circular segment that rolls along a flat track, so as the leaf rises it also moves back from the channel. Two printed toothed segments (pitch radius 55 mm) are glued to the outer faces of the heel and mesh with printed racks on abutment A, so they cannot slip. When closed, the segments sit on the racks and the nose rests on the seat at B: structurally a simply supported span with a rocking support. Opening 80 deg rolls the heel back 77 mm, which keeps the raised leaf well out of the channel.

## Opening mechanism

* **Segments and racks:** module 2; the rack tooth phase is set so a rack tooth sits in a segment gap at the contact point.
* **Ballast:** a box with 6 M10 nuts hangs on a skewer through both segments behind the heel (about 20 % of the leaf moment, enough to lighten the pull and keep the winch line taut).
* **Drive:** a two-leg winch line (bridle) is tied to skewer stubs at the two segment centres, which always move straight back by R x angle. A winch on a pedestal level with the roll centre pulls them back, which rolls the leaf open with a nearly constant pull. Paying out lets the nose-heavy leaf roll closed.

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

1. Pull the nose lock bolt.
2. Wind the winch (about 1.5 turns); the leaf rolls back and up.
3. Lift the pawl and pay out slowly to close; push the nose bolt in.

### Locking

**Nose bolt lock** at B. The racks' end teeth act as travel stops, and the ratchet holds the leaf open.

### Optional Arduino automation

Optional: 28BYJ-48 directly on the winch axle (peak about 15 N mm, half the motor's usable torque). Firmware profile `BRIDGE_ID 6`. Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

| Load | Location | Mechanism | Method |
|---|---|---|---|
| 386 N (39.4 kg) | leaf girder +y diagonal 13 (x=249) | hot-glue lap joint shear at web end | 3-D frame model |
| 388 N (39.5 kg) | leaf girder +y diagonal 11 (x=199) | hot-glue lap joint shear at web end | 3-D frame model |
| 392 N (40.0 kg) | leaf girder -y diagonal 11 (x=199) | hot-glue lap joint shear at web end | 3-D frame model |
| 400 N (40.8 kg) | leaf girder -y diagonal 13 (x=249) | hot-glue lap joint shear at web end | 3-D frame model |
| 411 N (41.9 kg) | leaf girder -y diagonal 4 (x=23) | hot-glue lap joint shear at web end | 3-D frame model |
| 439 N (44.7 kg) | leaf girder +y diagonal 4 (x=23) | hot-glue lap joint shear at web end | 3-D frame model |

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): 0.25
* Load per gram of wood: 4.9 N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: enough
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

* Rolling without slip (teeth) about the instantaneous contact point; the closed-state contact is modelled as a compression-only vertical support plus a horizontal tooth reaction.
* The segment plates are glued to the heel post and top chord over about 880 mm2 per side.
* Ballast is partial (about 20 %); a full-size Scherzer bridge would be fully balanced, but that needs about 25 nuts here.

## CAD

| File | Content |
|---|---|
| [`cad/source/design.py`](cad/source/design.py) | Parametric source (CadQuery + shared `bridgelib`) |
| [`cad/stl/`](cad/stl/) | 29 individual part models ([index](cad/stl/index.csv): printable = PLA only) |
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
| P01 | Rolling segment R55 m2 (toothed) | 2 | 0.2 | 3 | 40 % | flat (axis vertical) | none | 11.7 |
| P09 | Track rack 15T m2 | 2 | 0.2 | 3 | 40 % | back face down, teeth up | none | 4.2 |
| P07 | Counterweight box (6 x M10 nuts) | 1 | 0.2 | 3 | 15 % | open side up | none | 6.3 |
| P06 | Bearing pedestal (seat) | 1 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 22.3 |
| P05 | Winch frame | 1 | 0.2 | 3 | 25 % | base flat | none | 11.4 |
| P04 | Winch drum with ratchet wheel | 1 | 0.2 | 3 | 50 % | axis vertical, crank arm down | none | 7.2 |
| P03 | Ratchet pawl | 1 | 0.2 | 3 | 100 % | flat | none | 0.3 |
| P02 | Crank 30 mm | 1 | 0.2 | 3 | 60 % | arm flat, peg up | none | 3.0 |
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
  working load (15.8 kg) unless you are deliberately testing to failure behind a shield.
* Safety: [docs/safety.md](../docs/safety.md) (hot glue burns, knife cuts, pinch points at hinges and gears,
  falling ballast).
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be +-40 %.
  PLA softens above ~55 C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {'0.00': 0, '0.50': 0, '1.00': 0} overlapping part pairs,
  meshes watertight: yes, all printed parts fit 245 mm: yes.
