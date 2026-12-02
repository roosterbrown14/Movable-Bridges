# D03 Vertical lift bridge

The whole span rises 85 mm on four counterweighted ropes between four lattice towers.

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **385 N (39.2 kg)**, estimate, not tested |
| Recommended working load | **154 N (15.7 kg)** (failure / 2.5) |
| Midspan deflection at working load | 6.2 mm (estimate) |
| Governs | span girder -y diagonal 2 (x=-1): hot-glue lap joint shear at web end |
| Bridge mass (excl. ballast) | 233 g (wood + skewer 106 g, PLA 112 g, glue 8 g) |
| Ballast | 42 g (4 x M10 nut) |
| Strength-to-weight | 168 x own weight |
| Peak operating torque / handle force | 5 N mm / 0.16 N |
| Boat clearance when open | 9 mm outside the 120 x 180 mm envelope |
| Estimated cost | **$6.92 CAD** |
| Materials | 78 craft sticks, 18 skewers, 5.33 m string, 8 g glue, 118 g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

A simply supported 286 mm Warren deck truss sits on printed seats at both abutments. To open, the **whole span rises vertically by 85 mm**, staying level. Four ropes (one per corner) run up to 30 mm pulleys on two overhead skewer axles and down to four **counterweight boxes**. The four towers are lattice columns of four skewers each, braced with craft sticks. Because the span stays a simple beam, it is structurally the most efficient layout. The price is the towers, eight ropes and a synchronising loop, and a fixed clearance limit set by the tower height.

## Opening mechanism

* Each end has one skewer **axle** across the top of its two towers carrying two pressed-on lift pulleys.
* A **crossed string loop** between small sync pulleys at the middle of each axle makes the B-end axle turn opposite to the A-end axle, so both ends of the span rise together.
* A **crank** on the A-end axle lifts the span; a **ratchet** and pawl hold it at any height. The counterweights balance about 80 % of the span weight, so the span is slightly heavy and settles back onto its seats.

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

1. Turn the crank (about 1 turn, 325 deg) until the pawl holds the span at the top.
2. To lower: hold the crank, lift the pawl, let the span down onto its seats.

### Locking

No separate lock: gravity seats the span on the printed pedestals, and their locating lips stop it sliding. The ratchet holds it in the raised position.

### Optional Arduino automation

Optional: 28BYJ-48 on the A-end axle in place of the crank (direct drive is enough, see the torque chart). Firmware profile `BRIDGE_ID 3`. Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

| Load | Location | Mechanism | Method |
|---|---|---|---|
| 385 N (39.2 kg) | span girder -y diagonal 2 (x=-1) | hot-glue lap joint shear at web end | 3-D frame model |
| 390 N (39.7 kg) | span girder +y diagonal 13 (x=251) | hot-glue lap joint shear at web end | 3-D frame model |
| 390 N (39.8 kg) | span girder +y diagonal 11 (x=205) | hot-glue lap joint shear at web end | 3-D frame model |
| 398 N (40.6 kg) | span girder -y diagonal 4 (x=45) | hot-glue lap joint shear at web end | 3-D frame model |
| 409 N (41.7 kg) | span girder -y diagonal 11 (x=205) | hot-glue lap joint shear at web end | 3-D frame model |
| 415 N (42.3 kg) | span girder +y diagonal 2 (x=-1) | hot-glue lap joint shear at web end | 3-D frame model |

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): 0.32
* Load per gram of wood: 3.6 N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: enough
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

* Counterweights are about 80 % of the span weight. The ropes always carry the counterweight load, so in the closed state they lift that load off the seats (modelled as upward forces at the corners).
* The towers carry only the rope loads (span self-weight). They are outside the live-load path and are not analysed for live load.
* Rope stretch and unequal rope length are adjusted with the tie-off knots during assembly (see assembly step 6).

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
| P09 | Bearing pedestal (seat) | 2 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 16.0 |
| P10 | Tower base | 4 | 0.2 | 3 | 25 % | base flat | none | 5.2 |
| P11 | Tower cap with axle bore | 4 | 0.2 | 3 | 25 % | top face down | none | 3.5 |
| P04 | Lift pulley 30 mm | 4 | 0.2 | 3 | 40 % | axis vertical | none (groove is a 45 deg V) | 3.5 |
| P08 | Sync pulley 16 mm | 2 | 0.2 | 3 | 40 % | axis vertical | none (groove is a 45 deg V) | 1.3 |
| P03 | Crank 30 mm | 1 | 0.2 | 3 | 60 % | arm flat, peg up | none | 3.0 |
| P07 | Ratchet wheel | 1 | 0.2 | 3 | 60 % | flat | none | 2.8 |
| P05 | Pawl lug (on tower cap) | 1 | 0.2 | 3 | 60 % | flat | none | 0.7 |
| P06 | Ratchet pawl | 1 | 0.2 | 3 | 100 % | flat | none | 0.3 |
| P01 | Rope lug | 4 | 0.2 | 3 | 60 % | flat | none | 1.2 |
| P02 | Counterweight box (1 x M10 nuts) | 4 | 0.2 | 3 | 15 % | open side up | none | 4.3 |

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
  working load (15.7 kg) unless you are deliberately testing to failure behind a shield.
* Safety: [docs/safety.md](../docs/safety.md) (hot glue burns, knife cuts, pinch points at hinges and gears,
  falling ballast).
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be +-40 %.
  PLA softens above ~55 C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {'0.00': 0, '0.50': 0, '1.00': 0} overlapping part pairs,
  meshes watertight: yes, all printed parts fit 245 mm: yes.
