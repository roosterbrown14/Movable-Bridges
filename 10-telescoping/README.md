# D10 Telescoping bridge (3 stages)

Three nested box-beam stages slide into each other; stage 3 travels twice as far as stage 2.

![closed](renders/iso_closed.png)

| | |
|---|---|
| Clear span | 250 mm (test-rig gap) |
| Deck width | 57 mm out-to-out (same for all 10 designs) |
| Predicted failure load | **227 N (23.1 kg)**, estimate, not tested |
| Recommended working load | **91 N (9.3 kg)** (failure / 2.5) |
| Midspan deflection at working load | 0.0 mm (estimate) |
| Governs | stage 3 box beam (x=100): box-beam bending (flange splice) / web glue shear |
| Bridge mass (excl. ballast) | 369 g (wood + skewer 260 g, PLA 78 g, glue 29 g) |
| Ballast | 0 g (0 x M10 nut) |
| Strength-to-weight | 63 x own weight |
| Peak operating torque / handle force | 6 N·mm / 0.21 N |
| Boat clearance when open | 65 mm outside the 120 × 180 mm envelope |
| Estimated cost | **$7.49 CAD** |
| Materials | 200 craft sticks, 1 skewers, 1.84 m string, 29 g glue, 82 g PLA |

> All loads, deflections and torques on this page are **analytical / numerical estimates**. Nothing has been
> built or load-tested yet. Treat failure loads as predictions until a physical test (see
> [testing guide](../docs/testing-guide.md)) confirms them.

## Concept

A **telescoping** bridge shortens itself instead of lifting or turning. Three box beams nest like a telescope. Stage 1 (69 × 60 mm) is fixed on the land on two pedestals and held down at its rear. Stage 2 (63 × 48) slides inside it, and stage 3 (57 × 36, the 57 mm deck) slides inside stage 2. Extended, the stages overlap by 60 mm and stage 3's tip rests on the seat at B. Retracted, everything nests inside stage 1, entirely behind the abutment face. Each overlap is a moment connection made of two pairs of slider pads (front-bottom and rear-top). It is the heaviest design because the stages must be hollow and closed, but the channel is left completely clear with nothing raised.

## Opening mechanism

* **Cables:** extend cable E1 runs from the winch drum, round a pulley under stage 1's front and back to stage 2's rear lug. Retract cable R1 runs from the drum straight to the same lug, wound the opposite way. Stage 3 is slaved to stage 2 by cables E2 (anchored at stage 1's front, round a pulley under stage 2's front, to stage 3's rear) and R2 (same anchor, round a pulley under stage 2's rear, to stage 3's rear). Result: stage 3 always moves exactly twice as far as stage 2.
* All cables run under stage 1. The lugs reach them through slots in the bottom flanges.
* Pads: 1 mm printed PLA slider pads, greased.

![opening animation](animations/opening.gif)

| Closed | Open |
|---|---|
| ![](renders/front_closed.png) | ![](renders/front_open.png) |

### Operation (manual, default)

1. Pull the nose bolt at B.
2. Wind the winch (about 2.8 turns) to retract; stage 3 disappears into stage 2, and both into stage 1.
3. Reverse to extend until stage 3 sits on the B seat; push the nose bolt in.

### Locking

**Nose bolt** at B on stage 3. The winch ratchet holds the stages against the cables; **rear hold-down bolt** on stage 1's rear pedestal resists the uplift caused by the cantilevered stages.

### Optional Arduino automation

Optional: 28BYJ-48 on the winch axle (friction-only load). Firmware profile `BRIDGE_ID 10`. Wiring and firmware: [electronics](../electronics/README.md), [firmware](../firmware/bridge_controller/).

## Engineering results

![load vs deflection](charts/load_deflection.png)

![failure loads](charts/failure_loads.png)

Lowest predicted failure modes:

| Load | Location | Mechanism | Method |
|---|---|---|---|
| 227 N (23.1 kg) | stage 3 box beam (x=100) | box-beam bending (flange splice) / web glue shear | 3-D frame model |
| 293 N (29.8 kg) | stage 1 box beam (x=-19) | box-beam bending (flange splice) / web glue shear | 3-D frame model |
| 306 N (31.2 kg) | stage 1 rear pedestal (hold-down bolt) | hold-down bolt shear (uplift) | 3-D frame model |
| 362 N (36.9 kg) | stage 2 box beam (x=-40) | box-beam bending (flange splice) / web glue shear | 3-D frame model |
| 427 N (43.5 kg) | deck planks under the loading block | plank bending across the girders | hand calculation (simply supported plank) |
| 1300 N (132.5 kg) | front bottom slider pads, stage 2 in 1 | flange crushing across the grain under the pad | 3-D frame model |

![opening torque](charts/opening_torque.png)

* Material utilisation (mass-weighted mean member utilisation at failure): 0.34
* Load per gram of wood: 0.9 N/g
* 28BYJ-48 stepper on the crank shaft without extra gearing: enough
* Data: [`data/`](data/) (load-deflection, all failure modes, member forces at working load, torque curve, summary)

### Design-specific assumptions

* Stage flanges: 2 plies of longitudinal sticks with staggered butt joints (50 % effective in tension at a splice). Webs: vertical stick slats glued to the flange edges. The deck planks on each stage carry wheel/foot loads across the grain.
* Slider pads are 1 mm thick, which leaves no vertical play; sand to fit. Each overlap end has top and bottom contacts, solved as compression-only.
* Pad friction coefficient 0.25 (greased PLA on wood); pulley losses add 10 % per pulley.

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
* [1:1 girder template (PDF, 1 Letter pages)](drawings/girder_template_1to1.pdf)

## Bill of materials

Full table: [bom/bom.md](bom/bom.md) / [bom/bom.csv](bom/bom.csv).

### Printed parts

| Part | Name | Qty | Layer (mm) | Walls | Infill | Orientation | Supports | g each |
|---|---|---|---|---|---|---|---|---|
| P10 | Bearing pedestal (seat) | 4 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 6.0 |
| P11 | Bearing pedestal (seat) | 1 | 0.2 | 3 | 25 % | top face down (flat on bed) | none | 20.3 |
| P05 | Slider pad 16 × 16 × 1 | 16 | 0.2 | 3 | 60 % | flat | none | 0.3 |
| P01 | Cable lug (through the flange slot) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 0.5 |
| P02 | Cable lug (through the flange slot) | 2 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 0.7 |
| P03 | Cable lug (through the flange slot) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 0.9 |
| P04 | Cable pulley 12 mm | 2 | 0.2 | 3 | 40 % | axis vertical | none (groove is a 45° V) | 0.5 |
| P09 | Winch frame | 1 | 0.2 | 3 | 25 % | base flat | none | 10.8 |
| P08 | Winch drum with ratchet wheel | 1 | 0.2 | 3 | 50 % | axis vertical, crank arm down | none | 7.2 |
| P07 | Ratchet pawl | 1 | 0.2 | 3 | 100 % | flat | none | 0.3 |
| P06 | Crank 30 mm | 1 | 0.2 | 3 | 60 % | arm flat, peg up | none | 3.0 |
| P12 | Lock bolt guide (fixed) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 3.0 |
| P13 | Lock bolt guide (on leaf) | 1 | 0.2 | 3 | 25 % | base flat | none (bore is horizontal 3.4 mm) | 0.9 |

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
  working load (9.3 kg) unless you are deliberately testing to failure behind a shield.
* Safety: [docs/safety.md](../docs/safety.md) (hot glue burns, knife cuts, pinch points at hinges and gears,
  falling ballast).
* Limitations: hot-glue strength varies a lot between builders; the failure load could easily be ±40 %.
  PLA softens above about 55 °C, so do not leave the bridge in a hot car or in sun behind glass.
* Validation of this model: interference check closed / half / open = {'0.00': 0, '0.50': 0, '1.00': 0} overlapping part pairs,
  meshes watertight: yes, all printed parts fit 245 mm: yes.
