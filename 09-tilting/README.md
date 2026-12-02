# D09 Tilting bridge (eyelid)

A plan-curved deck and its arch tilt 45 deg together about the bridge axis, like an eyelid.

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **177 N (18.1 kg)**, estimate, not tested |
| Recommended working load | **71 N (7.2 kg)** (failure / 2.5) |
| Midspan deflection at working load | 0.4 mm (estimate) |
| Governs | hub A axle stub (vertical): skewer pin shear |
| Bridge mass (excl. ballast) | 252 g (wood + skewer 84 g, PLA 149 g, glue 18 g) |
| Ballast | 0 g (0 x M10 nut) |
| Strength-to-weight | 72 x own weight |
| Peak operating torque / handle force | 24 N mm / 0.79 N |
| Boat clearance when open | 13 mm outside the 120 x 180 mm envelope |
| Estimated cost | **$6.31 CAD** |
| Materials | 69 craft sticks, 1 skewers, 1.17 m string, 18 g glue, 156 g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

Modelled on the Gateshead Millennium Bridge. The deck is **curved in plan** (circular arc, 100 mm sagitta), with a vertical arch above the straight line between the two hubs. Five string hangers tie the deck to the arch. Deck and arch both fix into two printed end hubs that turn on skewer stub axles along the bridge's own axis. Tilting the whole frame 45 deg about that axis lifts the deck crown about 70 mm above the bearing level at the crown, while the arch tips down to 45 deg on the other side. The boat passes under both. Structurally it is the only design that works in three dimensions: the deck carries load by bending and **torsion**, the hangers pull it towards the arch, and the hubs and axle stubs collect everything.

## Opening mechanism

* **Spine:** a 24 x 28 mm box beam of craft sticks (2-ply flanges, stacked-stick webs) in seven straight segments joined by printed **collars** at the kinks. 57 mm deck planks run square across the spine.
* **Arch:** 3 plies x 2 sticks deep (6 x 20 mm) of laminated craft sticks in seven segments with printed collars.
* **Drive:** a 40-tooth gear sector glued to hub A's outer face meshes with a 12-tooth pinion on a crank shaft (3.33:1), so 150 deg of crank tilts the frame 45 deg. A ratchet pawl on the pinion holds it.

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

1. Lift the closed-position stop pawl.
2. Turn the crank about 150 deg; the deck rises and the arch lowers.
3. Reverse to close until the deck sits on its stop.

### Locking

The gear train, with a ratchet on the pinion, holds any angle. At the closed position both hubs bear on printed stops on their pedestals, which share the torsional reaction of an off-axis deck load.

### Optional Arduino automation

Optional: 28BYJ-48 on the pinion shaft. The peak is about 24 N mm at the crank (the unbalanced deck needs about 80 N mm at the hub), which is at the limit of direct drive, so the firmware profile `BRIDGE_ID 9` assumes an extra printed 3:1 reduction for margin. Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

| Load | Location | Mechanism | Method |
|---|---|---|---|
| 177 N (18.1 kg) | hub A axle stub (vertical) | skewer pin shear | 3-D frame model |
| 258 N (26.3 kg) | hub B axle stub (vertical) | skewer pin shear | 3-D frame model |
| 321 N (32.7 kg) | deck spine segment 2 | box-beam bending / torsion (glue seams, splices) | 3-D frame model |
| 362 N (36.9 kg) | deck spine segment 3 | box-beam bending / torsion (glue seams, splices) | 3-D frame model |
| 370 N (37.8 kg) | deck spine segment 5 | box-beam bending / torsion (glue seams, splices) | 3-D frame model |
| 375 N (38.2 kg) | deck spine segment 1 | box-beam bending / torsion (glue seams, splices) | 3-D frame model |

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): 0.15
* Load per gram of wood: 2.1 N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: enough
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

* Collars make the spine and arch continuous at the kinks (they are glued sleeves 16 mm and 12 mm long).
* Hub axle stubs are single-shear 3 mm skewers (no inner bearing is possible because the channel side is open); they govern.
* The test load is applied at the deck crown node (the 80 mm loading block is shorter than one spine segment).
* The arch is checked for out-of-plane buckling over half its length (hangers give some lateral support).

## CAD

| File | Content |
|---|---|
| [`cad/source/design.py`](cad/source/design.py) | Parametric source (CadQuery + shared `bridgelib`) |
| [`cad/stl/`](cad/stl/) | 22 individual part models ([index](cad/stl/index.csv): printable = PLA only) |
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
| P04 | Tilt hub (axle, spine and arch sockets) | 1 | 0.2 | 3 | 40 % | axle boss vertical | tree supports under the sockets | 20.3 |
| P11 | Bearing pedestal (seat) | 2 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 13.5 |
| P10 | Axle bearing block | 2 | 0.2 | 3 | 25 % | base flat on bed | none (bore is a horizontal 3.4 mm hole: bridges cleanly) | 2.8 |
| P05 | Tilt hub (axle, spine and arch sockets) | 1 | 0.2 | 3 | 40 % | axle boss vertical | tree supports under the sockets | 20.3 |
| P03 | Spine collar (hanger eyelet) | 6 | 0.2 | 3 | 30 % | flat | none | 5.9 |
| P01 | Arch collar (hanger eyelet) | 6 | 0.2 | 3 | 30 % | flat | none | 3.0 |
| P02 | Gear sector 40T m1.5 (65 deg) | 1 | 0.2 | 3 | 50 % | flat (axis vertical) | none | 2.8 |
| P09 | Bearing pedestal (seat) | 1 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 12.1 |
| P08 | Pinion bearing block | 1 | 0.2 | 3 | 25 % | base flat on bed | none (bore is a horizontal 3.4 mm hole: bridges cleanly) | 2.7 |
| P07 | Pinion 12T m1.5 | 1 | 0.2 | 3 | 50 % | flat (axis vertical) | none | 1.4 |
| P06 | Crank 30 mm | 1 | 0.2 | 3 | 60 % | arm flat, peg up | none | 3.0 |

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
  working load (7.2 kg) unless you are deliberately testing to failure behind a shield.
* Safety: [docs/safety.md](../docs/safety.md) (hot glue burns, knife cuts, pinch points at hinges and gears,
  falling ballast).
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be +-40 %.
  PLA softens above ~55 C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {'0.00': 0, '0.50': 0, '1.00': 0} overlapping part pairs,
  meshes watertight: yes, all printed parts fit 245 mm: yes.
