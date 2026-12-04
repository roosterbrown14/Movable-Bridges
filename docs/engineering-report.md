# Comparative engineering report: ten movable bridges in craft sticks, skewers, string and hot glue

> **Status: design study.** Every load, deflection, torque and failure prediction in this report comes from the
> analytical and numerical models described in sections 3-5. **None of the bridges has been built or load-tested.**
> Failure loads are estimates until a physical test confirms them ([testing guide](testing-guide.md)).
> The analysis is a linear-elastic 3-D frame model with hand-calculated capacities. No FEA of continua and no CFD
> were performed (none is needed for this problem).

## 1. Brief and fixed conditions

Ten mechanically different movable bridges, each spanning a **250 mm unsupported gap** and opening so that a model
boat can pass. Primary materials: wooden craft (popsicle) sticks, bamboo skewers, string and hot glue. PLA is used
only for mechanism parts and brackets.

To make the comparison fair, every design uses the same:

| Condition | Value |
|---|---|
| Clear gap between abutment faces | 250 mm |
| Deck width (out-to-out) | 57 mm (one half craft stick) |
| Boat navigation envelope | 120 mm wide channel (90 mm beam + 15 mm each side), 180 mm air draft above the water, any length |
| Test load | Rigid 80 × 57 mm loading block at midspan |
| Working load | Predicted failure load / 2.5 |
| Materials and prices | `bridgelib/materials.py` (section 2) |
| Drive | Hand crank, 30 mm handle radius; optional 28BYJ-48 stepper |

"Open" means **no part of the bridge enters the boat envelope**. This is checked geometrically from the CAD
model for every design (`nav_clear` in `bridgelib/bridge.py`, results in each `data/summary.json`).

## 2. Materials and assumptions

All values are **assumed design values**, set conservatively because craft materials vary a lot. Typical published
ranges are given for context: the USDA *Wood Handbook* (FPL-GTR-282) for birch, published tensile tests on bamboo
strands, and hot-melt EVA supplier lap-shear data.

| Material | Property used | Typical published range | Why reduced |
|---|---|---|---|
| Birch craft stick 114 × 10 × 2 mm | E = 10 GPa, f_t = 40 MPa, f_c = 30 MPa, f_b = 55 MPa, 0.65 g/cm3 | clear birch E 11-14 GPa, MOR about 100 MPa | grain run-out, rotary-cut veneer, defects (about 40 % of clear wood) |
| Stick across the grain (bearing) | 4 MPa | 5-7 MPa | small bearing areas, edge splits |
| Bamboo skewer 3 × 300 mm | E = 15 GPa, f_t = 120 MPa, cross-grain shear f_v = 15 MPa | 150-300 MPa tension | machined from culm wall, splits along fibres |
| Braided nylon mason line #18 | 200 N break, x 0.6 knot efficiency = **120 N** working | 25-40 kg catalogue | knots |
| EVA hot glue (mini sticks) | **effective lap shear 1.0 MPa**, G = 20 MPa (joint compliance), film 0.3 mm | 1.5-3 MPa fully wetted | hand-applied beads cover about 50 % |
| PLA (FDM, 0.2 mm layers) | f_t 35 MPa in-layer, 18 MPa across layers, bore bearing 30 MPa, E = 3 GPa | 50-60 MPa bulk | layer adhesion, infill |
| M10 hex nut ballast | 10.6 g each | DIN 934 | - |

Prices (CAD, late 2026 retail estimates, not quotes): craft sticks $2.50/150, skewers $1.50/100, mason line
$7.97/76 m, mini glue sticks $4.00/30, PLA $25/kg, M10 nuts $0.25.

## 3. Structural model

### 3.1 Truss bridges (D01-D08)

All eight truss bridges use the same **Warren deck truss** cross-section (`bridgelib/truss.py`):

* Two girders at 49 mm chord centres. **Chords** are 2 plies of sticks on edge (4 × 10 mm), glued face to face, with
  butt joints staggered half a stick apart. **Webs** are single sticks glued on the chord faces, alternating
  between the outer and inner face so no two webs share a face at a node.
* **Deck:** 57 mm planks across the top chords. They brace the compression chord continuously.
* **Bracing:** a skewer strut at every bottom node plus string X-bracing in the bottom plane, and string sway frames.
  D05 and D07 put the bottom bracing on top of the chords so the girder bottoms stay flush, for rolling and folding.

The **3-D frame model** (`bridgelib/frame3d.py`) has one node at every truss joint. Members are pin-jointed bars:

* **Webs:** axial stiffness includes the shear compliance of the two hot-glue laps, k = G A_lap / t.
* **Chords:** EA reduced by 10 % for splice slip.
* **Strings:** tension-only.
* **Bearings, rollers and slider pads:** compression-only links.
* **Supports:** stiff links to ground, so their reactions appear as member forces and can be checked.

The active set of tension-only and compression-only members is re-solved at every load step.

### 3.2 Box-beam and arch bridges (D09, D10)

* **D09:** a curved box-beam spine (24 × 28 mm: 2-ply flanges, stacked-stick webs) and a 6 × 20 mm laminated arch.
  Both are 3-D Euler-Bernoulli beam elements, with torsion, bending in both planes and axial force. The hangers are
  tension-only bars.
* **D10:** three nested box beams. Each overlap is modelled with **eight compression-only contact links** (front and
  rear, top and bottom, both sides), so the solver finds which slider pads bear.

### 3.3 Loads

* **Self-weight:** every CAD part's volume x density, plus a glue allowance, is lumped to the nearest structural node.
  Ties are split equally, for example a plank midway between the girders.
* **Ballast** and rope pre-tension are applied as point loads.
* **Test load P:** spread uniformly along the top chords under the 80 mm loading block and lumped to nodes. D09 and
  D10 take it at the deck node nearest midspan.

### 3.4 Capacity checks (first-failure criterion)

| Component | Check | Typical capacity |
|---|---|---|
| Web stick, tension | min(f_t A, tau_glue A_lap) | glue governs: 1.0 MPa x 10 × 10/sin(theta) = 115-150 N |
| Web stick, compression | min(Euler weak-axis buckling over the clear length, f_c A) | 150-300 N |
| Chord, tension | one ply carries the force at a butt splice: f_t A_ply | 800 N |
| Chord, compression | min(crushing, in-plane buckling; bottom chord also lateral buckling between struts) | 1200 N |
| Skewer pin (trunnion, hinge, bolt) | single shear f_v A = 15 × 7.07 | **106 N** |
| Deck plank under the block | 8 planks, simply supported between girders, UDL, f_b | 479 N |
| Seat / roller / pad bearing | 4 MPa across the grain x bearing area | 256-1000 N |
| String | 120 N knotted | |
| Box beam (D09, D10) | sigma = N/A + M_y/S_y + M_z/S_z <= 50 % f (one of two plies at a splice); web-flange glue seam shear flow; torsion shear flow at the glue seams | |
| Arch (D09) | combined stress + out-of-plane buckling over half the arch length | |
| Hinge pins at merged nodes (D07) | vector sum of the member forces arriving from one segment / pin capacity | 106 N |

The **predicted failure load** is the test load at which the first utilisation (demand / capacity) reaches 1.0. It
is found by interpolating between 28 non-linear load steps. The **deflection band** comes from re-solving with every
member's stiffness scaled by 0.75 and 1.30, bracketing the uncertainty in stick modulus and glue-joint slip.

### 3.5 Material efficiency

Two measures are reported:

* **Strength-to-weight** = failure load / bridge weight. Ballast is excluded because it is not structure.
* **Material utilisation** = the mass-weighted mean utilisation (capped at 1) of all checked structural members at the
  failure load. A value of 1 would mean every member fails at once, the ideal "minimum material" design.

## 4. Mechanism model

Opening torque uses the **energy (virtual work) method**:

* U(s) = sum of m g z_cg over every moving part, ballast included, at opening fraction s, taken from the same CAD poses
  that drive the animations.
* The crank angle phi(s) comes from the kinematics: gear ratio, drum radius times the change in winch-line length, or
  the rack pitch radius.
* The crank torque is T = dU/dphi, plus a friction allowance of 15-25 % of |dU/dphi| (pulleys, gears, strings). For
  horizontal mechanisms (swing, sliding, telescoping) a constant torque from bearing, rolling or pad friction is added.

Opening and closing torques are both plotted. A positive closing torque means the bridge must be held back as it
closes; a negative one means it has to be driven closed.

## 5. Geometry validation

For every design (`bridgelib/validate.py`, results in `data/validation.json`):

* Every unique part mesh is **watertight**, and every printed part fits a **245 mm cube**.
* **Interference:** each pair of parts with overlapping bounding boxes is intersected (manifold3d boolean) at
  opening fractions 0, 0.5 and 1. Overlaps under 1 mm3 count as contact; glued faces touch.

  Deliberate exceptions are listed in the code: strings wrapped or tied round printed parts, printed supports
  standing on the abutment blocks, skewers through drilled 3.2 mm holes in the D08 balance beams, and winch lines.
  Winch lines are straight-line approximations.

  The folding bridge (D07) was also checked at eight positions through its fold.
* The **boat envelope** clearance at full opening is positive for all ten designs.

**Final result: 0 interfering part pairs in all 30 checked poses.** During design, the check found and drove the
fix of about 40 real clashes. Examples:

* truss end diagonals running through the seat pedestal, which led to end posts with bottom-chord bearings
* a 15° gear phase error on the swing-bridge pinion
* a rack half a tooth out of phase
* a folding direction error, and hinge plates that would collide after a 180° fold
* counterweights that hit the raised leaf
* collar clearances on the curved spine

## 6. Results

| Design | Failure load | Working load | Deflection at working load | Mass (no ballast) | Strength / weight | Utilisation | Governing failure |
|---|---|---|---|---|---|---|---|
| D01 Single-leaf trunnion bascule | 40.5 kg | 16.2 kg | 5.6 mm | 147 g | 276× | 0.27 | leaf girder -y diagonal 5 (x=48): hot-glue lap joint shear at web end |
| D02 Double-leaf bascule | 17.7 kg | 7.1 kg | 5.2 mm | 255 g | 70× | 0.13 | leaf B trunnion stub (+y): skewer pin shear |
| D03 Vertical lift bridge | 39.2 kg | 15.7 kg | 6.2 mm | 233 g | 168× | 0.32 | span girder -y diagonal 2 (x=-1): hot-glue lap joint shear at web end |
| D04 Centre-pivot swing bridge | 39.5 kg | 15.8 kg | 5.8 mm | 260 g | 152× | 0.14 | span girder -y diagonal 16 (x=23): hot-glue lap joint shear at web end |
| D05 Retractable sliding bridge | 40.5 kg | 16.2 kg | 5.8 mm | 273 g | 149× | 0.14 | span girder -y diagonal 16 (x=28): hot-glue lap joint shear at web end |
| D06 Rolling bascule (Scherzer) | 39.4 kg | 15.8 kg | 5.3 mm | 194 g | 203× | 0.25 | leaf girder +y diagonal 13 (x=249): hot-glue lap joint shear at web end |
| D07 Folding articulated bridge | 19.6 kg | 7.8 kg | 2.1 mm | 203 g | 96× | 0.11 | joint 1-2 deck-level hinge pin (-y): skewer pin shear |
| D08 Counterweighted drawbridge (balance beam) | 38.2 kg | 15.3 kg | 5.9 mm | 217 g | 176× | 0.25 | leaf girder -y diagonal 2 (x=5): hot-glue lap joint shear at web end |
| D09 Tilting bridge (eyelid) | 18.1 kg | 7.2 kg | 0.4 mm | 252 g | 72× | 0.15 | hub A axle stub (vertical): skewer pin shear |
| D10 Telescoping bridge (3 stages) | 23.1 kg | 9.3 kg | < 0.1 mm* | 369 g | 63× | 0.34 | stage 3 box beam (x=100): box-beam bending (flange splice) / web glue shear |

\* For D10 the midspan load sits directly over stage 2's front slider pads, so midspan deflects very little.
Deflection elsewhere is larger.

| Design | Peak crank torque | Handle force | Stepper direct? | Boat clearance | Sticks / skewers / string / glue / PLA | Cost |
|---|---|---|---|---|---|---|
| D01 | 35 N·mm | 1.16 N | needs 3:1 | 34 mm | 72 / 2 / 3.2 m / 8 g / 56 g | $3.74 |
| D02 | 28 N·mm | 0.93 N | marginal | 31 mm | 102 / 4 / 5.9 m / 12 g / 128 g | $7.11 |
| D03 | 5 N·mm | 0.16 N | yes | 9 mm | 78 / 18 / 5.3 m / 8 g / 118 g | $6.92 |
| D04 | 2 N·mm | 0.08 N | yes | 63 mm | 129 / 3 / 5.4 m / 16 g / 89 g | $6.28 |
| D05 | 1 N·mm | 0.04 N | yes | 62 mm | 126 / 4 / 4.9 m / 16 g / 105 g | $7.10 |
| D06 | 15 N·mm | 0.49 N | yes | 63 mm | 68 / 3 / 3.8 m / 9 g / 106 g | $6.50 |
| D07 | 38 N·mm | 1.26 N | needs 3:1 | 63 mm | 76 / 7 / 5.0 m / 9 g / 107 g | $5.40 |
| D08 | 4 N·mm | 0.14 N | yes | 49 mm | 92 / 11 / 5.1 m / 11 g / 90 g | $7.49 |
| D09 | 24 N·mm | 0.79 N | marginal (3:1 used) | 13 mm | 69 / 1 / 1.2 m / 18 g / 156 g | $6.31 |
| D10 | 6 N·mm | 0.21 N | yes | 65 mm | 200 / 1 / 1.8 m / 29 g / 82 g | $7.49 |

Full data: [`data/comparison.csv`](../data/comparison.csv) and each design's `data/` folder.

![failure loads](../charts/failure_load_comparison.png)

### 6.1 What the numbers say

1. **Hot glue is the weak link in every simply supported truss.** Six designs (D01, D03, D04, D05, D06 and D08) fail
   within 38-41 kg at a web-end glue lap. Their capacities are well balanced: the deck planks are within 20 % (48.8
   kg) and the trunnion pins within 5 % (D01). Making the trusses heavier would not help; **bigger glue laps**
   would (section 9).
2. **Putting a pin or joint in the main load path halves the capacity.** In the double-leaf bascule (D02) each leaf
   is a propped cantilever, so each trunnion stub carries 0.62 x the test load. The folding bridge's (D07) deck-level
   hinge pins carry the full top-chord force. In the tilting bridge (D09) the two hub stubs collect every load,
   including the torsion from a crown load 100 mm off the tilt axis. A 3 mm bamboo skewer in single shear (106 N)
   then governs at 17-20 kg.
3. **The telescoping bridge (D10) is the heaviest and least efficient.** Its stages must be closed hollow boxes that
   nest, each carrying its own deck. It still reaches 23 kg because box beams have high bending stiffness.
4. **Balance makes operating effortless.** The four bridges whose motion is horizontal or balanced (D03, D04, D05,
   D08) need under 6 N·mm at the crank. The 28BYJ-48 could drive them directly, with plenty of margin. Only the
   unbalanced lifting leaves (D01, D07) need extra gearing for automation.
5. **The rolling bascule (D06) is the best balanced design.** It is light (194 g), strong (39 kg), opens with 15 N·mm,
   and rolls back 77 mm to keep the raised leaf well clear of the channel.

## 7. Comparison and ranking

![ranking](../charts/comparison_ranking.png)

![metrics](../charts/comparison_metrics.png)

Overall ranking (mean of the five ranks, equal weights):

1. **D01 single-leaf bascule.** Lightest, cheapest, strongest per gram, simplest. It needs a gear reduction for
   motorised use.
2. **D06 rolling bascule.** Nearly as light; 39 kg; low torque; elegant.
3. **D04 centre-pivot swing.** Strong, almost no operating effort, and only one gear mesh. It needs a lot of land.
4. **D05 retractable sliding.** Strongest (40.5 kg) but long and heavy (seven roller stations).
5. **D08 balance-beam drawbridge.** Perfectly balanced at every angle. Ballast and gantry towers add mass and cost.
6. **D03 vertical lift.** Structurally ideal (simple span), but has the most strings and the lowest boat clearance (9 mm).
7. **D07 folding.** Cheapest of the complex ones, but hinge pins govern and it has the most moving parts.
8. **D09 tilting.** The most spectacular, but the hub stubs and spine torsion limit it to 18 kg.
9. **D02 double-leaf bascule.** Trunnion stubs govern at 17.7 kg, and it has two of everything.
10. **D10 telescoping.** Heaviest (369 g) and least efficient, but the channel is completely clear and the drive is effortless.

A different weighting changes the order. If strength matters most, D05, D01, D04 and D06 lead. If you want the most
to learn from about mechanisms, D07, D10 and D09 are the most interesting builds.

## 8. Failure modes and effects (FMEA)

| Failure mode | Where | Effect | Likely cause | Detection | Mitigation in the design |
|---|---|---|---|---|---|
| Web glue lap shears | End-panel diagonals (D01, D03-D06, D08) | Girder loses shear capacity; sudden collapse of one panel | Thin or cold glue, small lap | Cracking sound, web separating from chord | Full-coverage beads, 30 min cure, warm surfaces. Future: gussets (section 9) |
| Skewer pin shears | Trunnions (D02), hinges (D07), hub stubs (D09) | Span drops at the support | Single-shear 3 mm pin | Pin visibly bending | Keep below working load; replace with a 3 mm steel rod or carbon tube |
| Hinge latch releases | D07 joint 1-2 | Segment folds under load | Latch not fully engaged | Latch position | Visual check before loading; the latch lever drops by gravity |
| Lock bolt not engaged | All nose locks | Leaf lifts or bounces under off-centre load | Operator | Bolt position | Locks drawn engaged in all CAD; the firmware warns before moving |
| String creep / slip | Lift ropes (D03), link strings (D08), hangers (D09) | Span out of level, leaf droop | Knot slip, nylon creep | Visual | Clove hitch + glue; re-tension after 24 h |
| Deck plank bending | All, under the loading block | Local deck failure at 48.8 kg | Point loads | Plank cracks | Use the 80 mm loading block, never a point load |
| Bearing crushing | Seats, rollers, pads | Local dent, misalignment | Small contact areas | Dents | Bearing areas sized at about 2× the working reaction |
| PLA creep / heat | All brackets | Slow sag | Above 50 °C (sun, car) | Sag | Keep below 40 °C |
| Gear tooth skip | D01, D04, D05, D09 | Sudden drop or jam | Backlash, flexible mounts | Clicking | Fixed centre distance; bearing towers glued down |
| Ratchet pawl miss | All winches | Leaf falls | Worn pawl | - | Always hold the crank before lifting the pawl |
| Counterweight drop | D02, D03, D06, D08 | Injury, damage | Glue failure | - | Boxes pinned or glued; never stand under them |

## 9. Sensitivity

![sensitivity](../charts/sensitivity.png)

Each design's predicted failure load was recomputed with the hot-glue, skewer-pin and stick strengths scaled from
50 % to 150 % (`simulations/scripts/sensitivity.py`). Each component's predicted failure load scales linearly with its
own capacity, so this is exact for the first failure.

* **Glue-governed trusses** (D01, D03-D06, D08) halve at 50 % glue strength (to about 19 kg). At 150 % they rise only
  to about 49 kg, because the deck planks (D03-D06) or the trunnion and heel pins (D01, D08) take over. **Better glue
  joints pay off up to about +25 %**; beyond that the planks or pins need upgrading too.
* **Pin-governed designs** (D02, D07, D09) are insensitive to glue and scale directly with pin strength. Replacing the
  critical skewer stubs with 3 mm steel rod, about 5× stronger in shear, would lift D02 to its web-glue limit (about 29 kg),
  D07 to about 42 kg (then segment-3 web glue governs) and D09 to about 33 kg (then spine torsion governs).
* A 25 % reduction in stick strength lowers the glue-governed trusses to 36.6 kg (the deck plank limit), so stick
  quality matters less than glue quality.

## 10. Limitations

* **Not tested.** Every result is a prediction. Hot-glue strength alone could move the failure loads by ±40 %.
* **Pin-jointed trusses.** Real glued joints are partly rigid, so secondary bending stresses are ignored (usually small
  for slender sticks).
* **Linear elastic up to first failure.** Hot-glue creep, post-failure redistribution and large deflections are not modelled.
* **Printed parts** are checked with hand calculations only (pin bearing, tooth shear, arm bending, pad bearing), not FEA.
* **Kinematics.** The D07 fold sequence is prescribed; in practice two strings and gravity set the middle segment.
* **Winch lines** are modelled as straight lines; wrap angles are ignored.
* **Open, moving states** are only checked for clearance and torque, not for wind or live load, because the bridges
  are not loaded while moving.
* **Materials.** Craft-stick properties vary between brands; the assumed values are deliberately conservative.

## 11. Recommendations / future improvements

1. **Gusset the end panels.** A half-stick gusset glued over each end-panel web lap doubles the glue area. The model
   suggests this would lift the six truss bridges from about 39 kg to the deck-plank limit (48.8 kg), for about 10 g.
2. **Replace critical skewer pins** with 3 mm steel rod (about $1) on D02, D07 and D09.
3. **D09:** a deeper spine (30 × 34 mm) with internal cross-diaphragms at the collars for torsion. Add a stop at each hub.
4. **D10:** single-ply webs are enough. Lighter flanges (1 ply + transverse deck planks) could save about 25 % of the mass.
5. **Instrument a test bridge.** Use a load cell under one seat and a dial gauge at midspan, and feed the measurements
   back into `materials.py` (glue shear strength first).

## 12. Conclusion

All ten designs open fully, clear the boat envelope and meet the 250 mm span, and all are predicted to carry at least
17 kg (about 70× their own weight). For a **first build**, D01 (single-leaf bascule) is lightest, cheapest and
strongest per gram, and D06 (rolling bascule) is the best all-rounder. For the most **mechanically interesting**
builds, choose D07 (folding), D09 (tilting) or D10 (telescoping), and expect about half the load capacity unless
their pins are upgraded.
