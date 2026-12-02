# Movable Bridges: ten mechanically operated bridges in craft sticks, skewers, string and hot glue

Ten miniature **movable bridges**, each spanning a **250 mm gap** and opening to let a model boat through. They use
ten genuinely different mechanisms, from a simple bascule to a Gateshead-style tilting "eyelid" and a three-stage
telescope. The structure is **craft (popsicle) sticks, bamboo skewers, string and hot glue**; **PLA** is used only for
gears, pulleys, hinges, bearings and brackets.

Every design includes a parametric CAD model and real files: per-part STL, STEP, assembled / open / exploded models,
an interactive viewer, dimensioned drawings and 1:1 templates. Each also has a full structural and mechanism analysis,
a bill of materials with cutting diagrams, numbered assembly steps with images, and an opening animation.

> **Design study, not yet built.** All loads, deflections and torques are **analytical / numerical estimates** from
> the models in [`bridgelib`](bridgelib/) (3-D frame solver + capacity checks + energy method). Failure loads are
> predictions until physically tested; see the [testing guide](docs/testing-guide.md).

![ranking](charts/comparison_ranking.png)

## The ten bridges

| Design | Closed | Opening |
|---|---|---|
| **[D01 Single-leaf trunnion bascule](01-single-leaf-bascule/README.md)**<br>One rigid leaf rotates 82 deg about stub trunnions; gear-sector and crank drive. | ![](01-single-leaf-bascule/renders/iso_closed.png) | ![](01-single-leaf-bascule/animations/opening.gif) |
| **[D02 Double-leaf bascule](02-double-leaf-bascule/README.md)**<br>Two balanced leaves rise 80 deg from each abutment; tail hold-downs carry the live load. | ![](02-double-leaf-bascule/renders/iso_closed.png) | ![](02-double-leaf-bascule/animations/opening.gif) |
| **[D03 Vertical lift bridge](03-vertical-lift/README.md)**<br>The whole span rises 85 mm on four counterweighted ropes between four lattice towers. | ![](03-vertical-lift/renders/iso_closed.png) | ![](03-vertical-lift/animations/opening.gif) |
| **[D04 Centre-pivot swing bridge](04-central-pivot-swing/README.md)**<br>A balanced 604 mm span turns 90 deg in plan on a printed geared turntable. | ![](04-central-pivot-swing/renders/iso_closed.png) | ![](04-central-pivot-swing/animations/opening.gif) |
| **[D05 Retractable sliding bridge](05-retractable-sliding/README.md)**<br>The whole span rolls straight back 270 mm onto the land on printed rollers (rack and pinion). | ![](05-retractable-sliding/renders/iso_closed.png) | ![](05-retractable-sliding/animations/opening.gif) |
| **[D06 Rolling bascule (Scherzer)](06-rolling-bascule/README.md)**<br>The leaf rolls back on toothed segments as it rises 80 deg; no fixed hinge. | ![](06-rolling-bascule/renders/iso_closed.png) | ![](06-rolling-bascule/animations/opening.gif) |
| **[D07 Folding articulated bridge](07-folding-articulated/README.md)**<br>Three hinged segments fold up like a carpenter's rule onto the land (Z-fold). | ![](07-folding-articulated/renders/iso_closed.png) | ![](07-folding-articulated/animations/opening.gif) |
| **[D08 Counterweighted drawbridge (balance beam)](08-counterweighted-drawbridge/README.md)**<br>Dutch-style drawbridge: overhead balance beams and strings form a parallelogram that balances the leaf at every angle. | ![](08-counterweighted-drawbridge/renders/iso_closed.png) | ![](08-counterweighted-drawbridge/animations/opening.gif) |
| **[D09 Tilting bridge (eyelid)](09-tilting/README.md)**<br>A plan-curved deck and its arch tilt 45 deg together about the bridge axis, like an eyelid. | ![](09-tilting/renders/iso_closed.png) | ![](09-tilting/animations/opening.gif) |
| **[D10 Telescoping bridge (3 stages)](10-telescoping/README.md)**<br>Three nested box-beam stages slide into each other; stage 3 travels twice as far as stage 2. | ![](10-telescoping/renders/iso_closed.png) | ![](10-telescoping/animations/opening.gif) |

## Results at a glance (estimates)

| Design | Failure load | Working load | Mass | Strength/weight | Cost | Complexity | Peak torque | Overall rank |
|---|---|---|---|---|---|---|---|---|
| [D01 Single-leaf trunnion bascule](01-single-leaf-bascule/README.md) | 40.5 kg | 16.2 kg | 147 g | 276x | $3.74 | 16.5 | 35 N mm | **1** |
| [D02 Double-leaf bascule](02-double-leaf-bascule/README.md) | 17.7 kg | 7.1 kg | 255 g | 70x | $7.11 | 35.5 | 28 N mm | **9** |
| [D03 Vertical lift bridge](03-vertical-lift/README.md) | 39.2 kg | 15.7 kg | 233 g | 168x | $6.92 | 41.5 | 5 N mm | **6** |
| [D04 Centre-pivot swing bridge](04-central-pivot-swing/README.md) | 39.5 kg | 15.8 kg | 260 g | 152x | $6.28 | 20.0 | 2 N mm | **3** |
| [D05 Retractable sliding bridge](05-retractable-sliding/README.md) | 40.5 kg | 16.2 kg | 273 g | 149x | $7.10 | 33.0 | 1 N mm | **4** |
| [D06 Rolling bascule](06-rolling-bascule/README.md) | 39.4 kg | 15.8 kg | 194 g | 203x | $6.50 | 19.5 | 15 N mm | **2** |
| [D07 Folding articulated bridge](07-folding-articulated/README.md) | 19.6 kg | 7.8 kg | 203 g | 96x | $5.40 | 45.5 | 38 N mm | **7** |
| [D08 Counterweighted drawbridge](08-counterweighted-drawbridge/README.md) | 38.2 kg | 15.3 kg | 217 g | 176x | $7.49 | 33.5 | 4 N mm | **5** |
| [D09 Tilting bridge](09-tilting/README.md) | 18.1 kg | 7.2 kg | 252 g | 72x | $6.31 | 24.5 | 24 N mm | **8** |
| [D10 Telescoping bridge](10-telescoping/README.md) | 23.1 kg | 9.3 kg | 369 g | 63x | $7.49 | 40.5 | 6 N mm | **10** |

Full comparison: [comparative engineering report](docs/engineering-report.md), [`data/comparison.csv`](data/comparison.csv).

* **Strongest:** D05 retractable sliding and D01 single-leaf bascule (about 40.5 kg predicted failure). Six
  simply supported truss bridges cluster at 38-41 kg, limited by **hot-glue web joints**.
* **Most efficient:** D01, at 276 times its own weight.
* **Weakest:** designs with a pin or joint in the main load path (D02 trunnions, D07 hinges, D09 hub axles; 17-20 kg).
* **Easiest to operate:** balanced or horizontal mechanisms (D03, D04, D05, D08, D10), at under 6 N mm on the crank.

## Engineering objectives and requirements

| Requirement | How it is met |
|---|---|
| Unsupported span >= 250 mm | Fixed 250 mm test gap; no pier in the channel (the swing bridge pivots on the bank) |
| Consistent deck width | 57 mm out-to-out (one half craft stick) on every design |
| Opening large enough for a boat | Geometric check that every open bridge clears a 120 x 180 mm boat envelope; clearances 9-65 mm |
| Maximise load for the material | Warren deck trusses with deck-braced compression chords and balanced capacities; strength-to-weight 63-276x |
| Locks where appropriate | Sliding bolt locks, tail hold-downs, joint latches, ratchets, closed stops (see each README) |
| Manual by default, Arduino optional | Crank on every design; one 10-profile Arduino sketch and wiring diagram for automation |
| Realistic wood connections | Staggered laminated splices, face-glued webs, clove-hitch strings, PLA hubs and collars, pins through printed bores |
| Account for glue, bending, buckling, string tension, load distribution | Each is a separate capacity check in the analysis ([report section 3](docs/engineering-report.md#3-structural-model)) |
| Jigs and guides | [Printable jigs](jigs/) plus 1:1 paper templates for every girder |
| Printable parts <= 250 mm | Every PLA part <= 245 mm (checked); largest is the 130 mm cutting guide |

## Design rationale (shared by all ten)

* **Warren deck truss** (D01-D08): the deck sits *on* the top chords and braces them continuously against buckling. The
  diagonals alternate faces so every glue joint is a simple face-to-face lap. The truss ends bear on **end posts**
  at bottom-chord level, which keeps every diagonal out of the seat pedestals.
* **Hot glue is assumed to be the weak link** (1.0 MPa effective lap shear). The joints are laid out so the glue sees
  shear, never peel.
* **Skewers as pins** run through 3.4 mm printed bores as **stub axles** that never cross the inside of a truss.
* **PLA only where the wood cannot do the job:** gears, pulleys, hinges, bearings, ballast boxes, slider pads. Never as
  the main structure.
* **Same rig, same load, same deck** for all ten, so the comparison is fair.

## Repository navigation

| Path | Content |
|---|---|
| `01-...` to `10-...` | One folder per bridge: `README.md`, `cad/` (source, stl, step, assemblies, exploded, viewer), `drawings/`, `renders/`, `animations/`, `charts/`, `data/`, `bom/` |
| [`bridgelib/`](bridgelib/) | Shared Python library: parts and printed-part models, truss builder, frame solver, analysis, BOM, drawings, renders, exports |
| [`docs/`](docs/) | [Engineering report](docs/engineering-report.md), [assembly guide](docs/assembly-guide.md), [testing guide](docs/testing-guide.md), [safety](docs/safety.md) |
| [`electronics/`](electronics/README.md) | Wiring and power diagrams, pin table, power budget, automation BOM, calibration |
| [`firmware/`](firmware/README.md) | Arduino Uno `bridge_controller` (10 profiles) |
| [`simulations/`](simulations/README.md) | Assumptions, sensitivity script and results |
| [`jigs/`](jigs/README.md) | Printable cutting guide, girder spacer, drill guide |
| [`charts/`](charts/), [`data/`](data/) | Comparison charts and tables |
| [`tests/`](tests/) | pytest: solver verification, design checks, firmware compilation |
| `build_all.py` | Regenerates every file from source |

## Bill of materials (all ten bridges)

Each design has a full BOM ([example](01-single-leaf-bascule/bom/bom.md)) in Markdown and CSV, with every column
(part id, description, dimensions, material, quantity, unit and total CAD cost, supplier, manufacturing notes),
purchased and manufactured parts listed separately, plus a cutting diagram.

Building **all ten** needs about:

| Material | Quantity | Est. cost (CAD) |
|---|---|---|
| Craft sticks 114 x 10 x 2 mm | 1012 (+10 % spare) | about $18.55 |
| Bamboo skewers 3 x 300 mm | 54 | about $0.81 |
| #18 nylon mason line | 42 m | about $5.24 |
| Hot glue | 135 g (about 47 mini sticks) | about $6.40 |
| PLA filament | 1037 g | about $25.93 |
| M10 nuts (ballast) | 22 | about $5.50 |
| **Total (sum of the ten BOMs)** | | **$64.34** |

The optional automation kit (Arduino Uno, stepper, E-stop, switches) adds about $45-70; see [electronics](electronics/README.md).

## Assembly, electronics, firmware, testing

* **Assembly:** each bridge's README has numbered steps with images. Shared techniques (cutting, gluing, girders on
  1:1 templates, string knots, printed-part fits) are in the [assembly guide](docs/assembly-guide.md).
* **Electronics and wiring:** [electronics/README.md](electronics/README.md). One Arduino Uno, one or two
  28BYJ-48 + ULN2003, a 2-pole latching E-stop, limit switches, traffic lights and a buzzer, on a 5 V 2 A supply
  with a 1 A polyfuse.
* **Firmware:** [firmware/README.md](firmware/README.md). Build with `-DBRIDGE_ID=n`; all ten profiles compile
  without warnings.
* **Testing:** [docs/testing-guide.md](docs/testing-guide.md): mechanism tests, step-loading procedure, recording
  template, comparison with predictions.

## Safety

Hot glue, knives, skewer points, pinch points in gears, hinges and folding joints, falling ballast, and destructive
load tests: see [docs/safety.md](docs/safety.md). Never exceed a bridge's **working load** unless testing to failure
behind a shield.

## Validation performed

* **Solver:** matches closed-form beam and truss results to within 1e-5 (`tests/test_frame3d.py`; the residual comes from tiny stabilising rotational springs), including
  tension-only and compression-only behaviour.
* **Geometry:** every part mesh is watertight, and every printed part fits a 245 mm cube.
* **Interference:** zero interfering part pairs at closed, half-open and open for all ten designs (D07 checked at
  eight fold positions).
* **Clearance:** every open bridge clears the boat envelope.
* **Firmware:** compiles for all ten profiles.
* **Models:** 363 individual part STLs and 134 STEP files (printed parts plus a full assembly per
  design), with 4 assembled / exploded models per design; 2126 placed parts in total.

## Known limitations

* **Not built, not tested.** Hot-glue strength alone could change the failure loads by +-40 %
  ([sensitivity](charts/sensitivity.png)).
* **Simplified models.** Trusses are pin-jointed; behaviour is linear up to the first failure; printed parts are
  checked by hand calculation, not FEA.
* **Kinematic approximations.** The folding bridge's middle segment follows a prescribed schedule, and winch lines
  are modelled as straight lines.

## Future improvements

1. Gusset plates on the end-panel web joints (predicted +20 % on the six glue-governed trusses).
2. Steel 3 mm pins in place of skewer stubs on D02, D07 and D09 (predicted about +65 to +115 %).
3. Build and load-test D01 and D06 first, and calibrate the glue strength in `bridgelib/materials.py`.
4. Lighter telescoping stages (D10) and a torsion-stiffened spine (D09).

## Rebuilding everything

```bash
pip install -r requirements.txt
python build_all.py                          # all designs + comparison (about 10 min on 4 cores)
python simulations/scripts/sensitivity.py
python electronics/make_diagrams.py
python jigs/source/make_jigs.py
pytest -q
```

MIT licence.
