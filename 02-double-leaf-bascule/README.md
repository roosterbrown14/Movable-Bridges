# D02 Double-leaf bascule

Two balanced leaves rise 80 deg from each abutment; tail hold-downs carry the live load.

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **174 N (17.7 kg)**, estimate, not tested |
| Recommended working load | **70 N (7.1 kg)** (failure / 2.5) |
| Midspan deflection at working load | 5.2 mm (estimate) |
| Governs | leaf B trunnion stub (+y): skewer pin shear |
| Bridge mass (excl. ballast) | 255 g (wood + skewer 113 g, PLA 122 g, glue 12 g) |
| Ballast | 21 g (2 x M10 nut) |
| Strength-to-weight | 70 x own weight |
| Peak operating torque / handle force | 28 N mm / 0.93 N |
| Boat clearance when open | 31 mm outside the 120 x 180 mm envelope |
| Estimated cost | **$7.11 CAD** |
| Materials | 102 craft sticks, 4 skewers, 5.94 m string, 12 g glue, 128 g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

Two 220 mm deck-truss leaves meet at midspan with a 2 mm gap. Each leaf turns on skewer stub trunnions 8 mm behind its abutment face. Behind the trunnion is an 88 mm **tail** carrying a box of M10 nuts that balances about 90 % of the leaf's weight. When closed, each leaf is a **propped cantilever**: the trunnion pushes up and a printed **tail hold-down** on the abutment presses down on the tail. That is the same load path as full-size Chicago-type double-leaf bascules. Because each leaf spans only half the gap as a cantilever, the leaves are short and light, but the trunnions and hold-downs take large forces. Each abutment needs a **pit** (a slot between two blocks) for the tail to swing into.

## Opening mechanism

* Each leaf has its own **ratchet winch** on the land behind the pit. The winch line runs down to a pulley on the pit floor and up to the counterweight box under the tail. Winding in pulls the tail down, so the leaf opens.
* The leaves are slightly nose-heavy (about 10 %), so they close under gravity when the pawl is lifted and the winch is let out under control.
* Opening angle 80 deg; at that angle the tips are 30 mm outside the boat channel.

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

1. Pull both midspan lock bolts back into the leaf-B guides.
2. Wind winch A, then winch B (or both together with two people). The pawls click.
3. To close, hold each crank, lift the pawl and let the leaf down slowly.
4. Push the lock bolts across into the leaf-A guides.

### Locking

**Tail hold-downs** (fixed, printed) resist the live load on the tail. **Midspan lock bolts** (two sliding skewers) transfer shear between the tips when the load is off-centre. With the standard centred test load they carry almost nothing, because each leaf takes its own half.

### Optional Arduino automation

Optional: one 28BYJ-48 per winch (two ULN2003 boards). The firmware profile `BRIDGE_ID 2` drives both motors in step. Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

| Load | Location | Mechanism | Method |
|---|---|---|---|
| 174 N (17.7 kg) | leaf B trunnion stub (+y) | skewer pin shear | 3-D frame model |
| 174 N (17.8 kg) | leaf A trunnion stub (-y) | skewer pin shear | 3-D frame model |
| 179 N (18.2 kg) | leaf A trunnion stub (+y) | skewer pin shear | 3-D frame model |
| 179 N (18.2 kg) | leaf B trunnion stub (-y) | skewer pin shear | 3-D frame model |
| 286 N (29.2 kg) | leaf A girder -y diagonal 2 (x=-63) | hot-glue lap joint shear at web end | 3-D frame model |
| 286 N (29.2 kg) | leaf B girder +y diagonal 10 (x=313) | hot-glue lap joint shear at web end | 3-D frame model |

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): 0.13
* Load per gram of wood: 1.5 N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: enough
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

* Each abutment has a pit 105 mm deep and 62 mm wide, open to the floor (two blocks with a gap), so the tail can swing down.
* Ballast: 4 M10 nuts per tail, about 90 % of the leaf moment (computed from the CAD masses).
* The midspan bolts are modelled as a vertical-shear-only coupling, so there is no arch thrust between the leaves.

## CAD

| File | Content |
|---|---|
| [`cad/source/design.py`](cad/source/design.py) | Parametric source (CadQuery + shared `bridgelib`) |
| [`cad/stl/`](cad/stl/) | 33 individual part models ([index](cad/stl/index.csv): printable = PLA only) |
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
| P01 | Trunnion hub plate | 4 | 0.2 | 3 | 25 % | plate flat on bed, boss up | none | 4.6 |
| P10 | Trunnion bearing tower | 4 | 0.2 | 3 | 25 % | base flat on bed | none (bore is a horizontal 3.4 mm hole: bridges cleanly) | 4.2 |
| P07 | Tail hold-down | 4 | 0.2 | 3 | 40 % | on its side (post flat on bed) | none | 5.5 |
| P06 | Counterweight box (1 x M10 nuts) | 2 | 0.2 | 3 | 15 % | open side up | none | 4.3 |
| P08 | Pit pulley bracket | 2 | 0.2 | 3 | 25 % | base flat on bed | none (bore is a horizontal 3.4 mm hole: bridges cleanly) | 2.8 |
| P09 | Pulley 20 mm | 2 | 0.2 | 3 | 40 % | axis vertical | none (groove is a 45 deg V) | 1.6 |
| P05 | Winch frame | 2 | 0.2 | 3 | 25 % | base flat | none | 11.4 |
| P04 | Winch drum with ratchet wheel | 2 | 0.2 | 3 | 50 % | axis vertical, crank arm down | none | 7.2 |
| P03 | Ratchet pawl | 2 | 0.2 | 3 | 100 % | flat | none | 0.3 |
| P02 | Crank 30 mm | 2 | 0.2 | 3 | 60 % | arm flat, peg up | none | 3.0 |
| P11 | Midspan lock guide (leaf A) | 4 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 0.9 |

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
  working load (7.1 kg) unless you are deliberately testing to failure behind a shield.
* Safety: [docs/safety.md](../docs/safety.md) (hot glue burns, knife cuts, pinch points at hinges and gears,
  falling ballast).
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be +-40 %.
  PLA softens above ~55 C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {'0.00': 0, '0.50': 0, '1.00': 0} overlapping part pairs,
  meshes watertight: yes, all printed parts fit 245 mm: yes.
