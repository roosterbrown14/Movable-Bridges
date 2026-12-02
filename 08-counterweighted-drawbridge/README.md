# D08 Counterweighted drawbridge (balance beam)

Dutch-style drawbridge: overhead balance beams and strings form a parallelogram that balances the leaf at every angle.

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **374 N (38.2 kg)**, estimate, not tested |
| Recommended working load | **150 N (15.3 kg)** (failure / 2.5) |
| Midspan deflection at working load | 5.9 mm (estimate) |
| Governs | leaf girder -y diagonal 2 (x=5): hot-glue lap joint shear at web end |
| Bridge mass (excl. ballast) | 217 g (wood + skewer 114 g, PLA 86 g, glue 11 g) |
| Ballast | 83 g (8 x M10 nut) |
| Strength-to-weight | 176 x own weight |
| Peak operating torque / handle force | 4 N mm / 0.14 N |
| Boat clearance when open | 49 mm outside the 120 x 180 mm envelope |
| Estimated cost | **$7.49 CAD** |
| Materials | 92 craft sticks, 11 skewers, 5.11 m string, 11 g glue, 90 g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

This is the classic **Dutch balance-beam drawbridge** (like Amsterdam's Magere Brug) at model scale. The leaf is hinged at its heel. Directly above the hinge, two **balance beams** of laminated craft sticks pivot on two lattice gantry towers. The front arm of each beam (244 mm) reaches out over the leaf and is joined to it by a vertical string. Hinge, beam pivot, string and leaf form a **parallelogram**: as the leaf rises the beams turn by exactly the same angle and the strings stay vertical. Ballast on the short rear arms (100 mm) therefore balances the leaf equally well at **every** angle, which a simple counterweighted bascule cannot do. When closed, the leaf is a simply supported span (hinge plus seat). The strings carry only the ballast-induced tension, not the live load.

## Opening mechanism

* **Balance beams:** 2-ply laminated sticks (4 x 10 mm), 344 mm long, on skewer stub pivots in the tower caps. A skewer cross-tie joins the two front ends so both beams move together.
* **Ballast:** a printed box of M10 nuts glued under each rear arm (about 80 % balance).
* **Drive:** each rear arm has a line that runs down to a guide pulley on the inside of its tower, 60 mm below the pivot, and on to one ratchet winch on the abutment. Hauling pulls the rear arms down and the leaf up. The guide pulleys keep the pull effective all the way to 82 deg. The leaf is about 20 % nose-heavy, so it closes under gravity when paid out.

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

1. Pull the nose lock bolt.
2. Wind the winch: the rear arms come down, the leaf rises to 82 deg.
3. To close, lift the pawl and pay out slowly; push the nose bolt in.

### Locking

**Nose bolt lock** at B. The ratchet holds the leaf open; the ballast means it never drops fast.

### Optional Arduino automation

Optional: 28BYJ-48 on the winch axle (balanced, so direct drive is enough). Firmware profile `BRIDGE_ID 8`. Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

| Load | Location | Mechanism | Method |
|---|---|---|---|
| 374 N (38.2 kg) | leaf girder -y diagonal 2 (x=5) | hot-glue lap joint shear at web end | 3-D frame model |
| 392 N (39.9 kg) | leaf girder -y diagonal 4 (x=50) | hot-glue lap joint shear at web end | 3-D frame model |
| 400 N (40.8 kg) | leaf girder +y diagonal 11 (x=206) | hot-glue lap joint shear at web end | 3-D frame model |
| 401 N (40.8 kg) | leaf girder +y diagonal 13 (x=251) | hot-glue lap joint shear at web end | 3-D frame model |
| 401 N (40.9 kg) | heel hinge pin (-y) | skewer pin shear | 3-D frame model |
| 408 N (41.6 kg) | leaf girder +y diagonal 2 (x=5) | hot-glue lap joint shear at web end | 3-D frame model |

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): 0.25
* Load per gram of wood: 3.3 N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: enough
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

* The strings are tension-only. In the closed state they carry the ballast-induced pull (pre-tension), and the beams are free to rotate on their pivots, so the live load goes to the hinge and seat.
* The towers are free-standing (no portal tie over the deck, because the raised leaf would hit it) and carry only the beam reactions.
* Beam splices: 2 plies, staggered butt joints, so 50 % of the section works in tension at a splice.

## CAD

| File | Content |
|---|---|
| [`cad/source/design.py`](cad/source/design.py) | Parametric source (CadQuery + shared `bridgelib`) |
| [`cad/stl/`](cad/stl/) | 47 individual part models ([index](cad/stl/index.csv): printable = PLA only) |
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
| P12 | Bearing pedestal (seat) | 1 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 16.0 |
| P01 | Heel hinge knuckle | 1 | 0.2 | 3 | 50 % | plate flat | none | 1.0 |
| P13 | Heel hinge bearing block | 2 | 0.2 | 3 | 25 % | base flat on bed | none (bore is a horizontal 3.4 mm hole: bridges cleanly) | 2.4 |
| P02 | Heel hinge knuckle | 1 | 0.2 | 3 | 50 % | plate flat | none | 1.0 |
| P14 | Tower base | 2 | 0.2 | 3 | 25 % | base flat | none | 5.2 |
| P15 | Tower cap with axle bore | 2 | 0.2 | 3 | 25 % | top face down | none | 3.5 |
| P04 | Beam pivot hub | 2 | 0.2 | 3 | 25 % | plate flat on bed, boss up | none | 1.5 |
| P03 | String lug (leaf) | 2 | 0.2 | 3 | 60 % | flat | none | 1.2 |
| P09 | Counterweight box (4 x M10 nuts) | 2 | 0.2 | 3 | 15 % | open side up | none | 5.1 |
| P08 | Winch frame | 1 | 0.2 | 3 | 25 % | base flat | none | 11.4 |
| P07 | Winch drum with ratchet wheel | 1 | 0.2 | 3 | 50 % | axis vertical, crank arm down | none | 7.2 |
| P06 | Ratchet pawl | 1 | 0.2 | 3 | 100 % | flat | none | 0.3 |
| P05 | Crank 30 mm | 1 | 0.2 | 3 | 60 % | arm flat, peg up | none | 3.0 |
| P11 | Guide pulley lug (on tower) | 2 | 0.2 | 3 | 60 % | flat | none | 1.1 |
| P10 | Guide pulley 20 mm | 2 | 0.2 | 3 | 40 % | axis vertical | none (groove is a 45 deg V) | 1.6 |
| P16 | Lock bolt guide (fixed) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 1.6 |
| P17 | Lock bolt guide (on leaf) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 0.9 |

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
  working load (15.3 kg) unless you are deliberately testing to failure behind a shield.
* Safety: [docs/safety.md](../docs/safety.md) (hot glue burns, knife cuts, pinch points at hinges and gears,
  falling ballast).
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be +-40 %.
  PLA softens above ~55 C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {'0.00': 0, '0.50': 0, '1.00': 0} overlapping part pairs,
  meshes watertight: yes, all printed parts fit 245 mm: yes.
