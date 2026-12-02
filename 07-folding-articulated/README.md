# D07 Folding articulated bridge

Three hinged segments fold up like a carpenter's rule onto the land (Z-fold).

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **192 N (19.6 kg)**, estimate, not tested |
| Recommended working load | **77 N (7.8 kg)** (failure / 2.5) |
| Midspan deflection at working load | 2.1 mm (estimate) |
| Governs | joint 1-2 deck-level hinge pin (-y): skewer pin shear |
| Bridge mass (excl. ballast) | 203 g (wood + skewer 86 g, PLA 102 g, glue 9 g) |
| Ballast | 0 g (0 x M10 nut) |
| Strength-to-weight | 96 x own weight |
| Peak operating torque / handle force | 38 N mm / 1.26 N |
| Boat clearance when open | 63 mm outside the 120 x 180 mm envelope |
| Estimated cost | **$5.40 CAD** |
| Materials | 76 craft sticks, 7 skewers, 5.03 m string, 9 g glue, 107 g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

The span is split into three short deck-truss segments (102, 92 and 78 mm) joined by two hinges. Opening folds them into a Z standing on abutment A, so the whole channel is clear and the folded bridge is only about 160 mm tall. The engineering problem is that a hinge cannot carry bending, so each joint must **lock** when the bridge is closed:

* **Joint 1-2:** hinge pins at **deck level** (the decks fold face to face). When closed, the top-chord compression passes through the pins, and a **latch** across the bottom chords carries the tension.
* **Joint 2-3:** hinge pins at **chord-bottom level** (the bottoms fold together). The pins carry the bottom-chord tension, and printed **bearing pads** on the top chords carry the compression by contact.

The joints are the weak links. The analysis checks the pins and the latch directly.

## Opening mechanism

* Segment 1 turns on stub pins at hinge A on printed bearing blocks.
* A lattice **mast** behind the abutment carries two pulleys. String S1 runs to the tip of segment 1 and string S3 to the tip of segment 3, each on its own ratchet winch at the mast foot.
* Hauling S1 lifts segment 1. Segment 2 hangs from the deck-level hinge, and hauling S3 folds segment 3 back up against it. Folded angles are 90 / 268 / 92 deg, so the faces diverge slightly and never jam.

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

1. Pull the nose bolt at B and flip up both bottom latches at joint 1-2.
2. Haul S1 and S3 together, keeping segment 2 hanging roughly vertical; the pawls hold each string.
3. To close, pay out S3 first until segment 3 is horizontal, then S1. Check that the joint 2-3 pads meet, then drop the joint 1-2 latches and push in the nose bolt.

### Locking

Two **joint latches** (printed levers on segment 2 hooking skewer pins on segment 1) are structural: they carry the bottom-chord tension at joint 1-2. The **nose bolt** at B holds segment 3 down.

### Optional Arduino automation

Optional but awkward: two steppers (one per string) and careful sequencing. The firmware profile `BRIDGE_ID 7` drives both winches with a programmable lag. Manual operation is recommended. Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

| Load | Location | Mechanism | Method |
|---|---|---|---|
| 192 N (19.6 kg) | joint 1-2 deck-level hinge pin (-y) | skewer pin shear | 3-D frame model (joint) |
| 203 N (20.7 kg) | joint 1-2 deck-level hinge pin (+y) | skewer pin shear | 3-D frame model (joint) |
| 206 N (21.0 kg) | joint 1-2 bottom latch (-y) | latch pin shear (bottom-chord tension) | 3-D frame model |
| 216 N (22.0 kg) | joint 2-3 bottom hinge pin (-y) | skewer pin shear | 3-D frame model (joint) |
| 216 N (22.1 kg) | joint 1-2 bottom latch (+y) | latch pin shear (bottom-chord tension) | 3-D frame model |
| 232 N (23.6 kg) | joint 2-3 bottom hinge pin (+y) | skewer pin shear | 3-D frame model (joint) |

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): 0.11
* Load per gram of wood: 2.2 N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: NOT enough (add the reduction described above)
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

* The fold sequence follows the scheduled angles (segment 1 up 90 deg, segment 2 +178 deg relative to it about the deck hinge, segment 3 -176 deg relative about the bottom hinge). In practice, gravity and the two strings set segment 2's angle.
* Hinge pins: single-shear 3 mm skewer stubs (106 N each). Latch: limited by the same pin (hook bending capacity is higher).
* Bearing pads at joint 2-3 are in full contact when closed (adjust with a drop of glue if there is a gap).

## CAD

| File | Content |
|---|---|
| [`cad/source/design.py`](cad/source/design.py) | Parametric source (CadQuery + shared `bridgelib`) |
| [`cad/stl/`](cad/stl/) | 65 individual part models ([index](cad/stl/index.csv): printable = PLA only) |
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
| P13 | Bearing pedestal (seat) | 1 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 16.0 |
| P03 | Hinge knuckle (plate) | 1 | 0.2 | 3 | 50 % | plate flat | none | 1.0 |
| P14 | Hinge A bearing block | 2 | 0.2 | 3 | 25 % | base flat on bed | none (bore is a horizontal 3.4 mm hole: bridges cleanly) | 2.4 |
| P04 | Hinge knuckle (plate) | 2 | 0.2 | 3 | 50 % | plate flat | none | 1.0 |
| P01 | Hinge knuckle (outer, offset) | 2 | 0.2 | 3 | 60 % | plate flat | none | 1.6 |
| P05 | Hinge knuckle (plate) | 2 | 0.2 | 3 | 50 % | plate flat | none | 1.0 |
| P02 | Hinge knuckle (outer, offset) | 2 | 0.2 | 3 | 60 % | plate flat | none | 1.6 |
| P18 | Latch pin lug (on segment 1) | 4 | 0.2 | 3 | 60 % | flat | none | 0.8 |
| P17 | Joint latch lever | 2 | 0.2 | 3 | 100 % | flat | none | 1.1 |
| P07 | Joint bearing pad | 4 | 0.2 | 3 | 60 % | flat | none | 0.9 |
| P06 | Hinge knuckle (plate) | 1 | 0.2 | 3 | 50 % | plate flat | none | 1.0 |
| P15 | Tower base | 1 | 0.2 | 3 | 25 % | base flat | none | 5.2 |
| P16 | Tower cap with axle bore | 1 | 0.2 | 3 | 25 % | top face down | none | 3.5 |
| P12 | Pulley 20 mm | 2 | 0.2 | 3 | 40 % | axis vertical | none (groove is a 45 deg V) | 1.6 |
| P11 | Winch frame | 2 | 0.2 | 3 | 25 % | base flat | none | 11.4 |
| P10 | Winch drum with ratchet wheel | 2 | 0.2 | 3 | 50 % | axis vertical, crank arm down | none | 7.2 |
| P09 | Ratchet pawl | 2 | 0.2 | 3 | 100 % | flat | none | 0.3 |
| P08 | Crank 30 mm | 2 | 0.2 | 3 | 60 % | arm flat, peg up | none | 3.0 |
| P21 | String cleat | 1 | 0.2 | 3 | 25 % | flat | none | 1.4 |
| P19 | Lock bolt guide (fixed) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 1.6 |
| P20 | Lock bolt guide (on leaf) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 0.9 |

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
  working load (7.8 kg) unless you are deliberately testing to failure behind a shield.
* Safety: [docs/safety.md](../docs/safety.md) (hot glue burns, knife cuts, pinch points at hinges and gears,
  falling ballast).
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be +-40 %.
  PLA softens above ~55 C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {'0.00': 0, '0.50': 0, '1.00': 0} overlapping part pairs,
  meshes watertight: yes, all printed parts fit 245 mm: yes.
