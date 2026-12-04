# Modelling assumptions

## Test definition
* Clear gap 250 mm. Bridges bear on printed pedestals (or design-specific supports) on abutment blocks.
* Test load: a rigid 80 × 57 mm block at midspan. On truss bridges the load is spread along the top chords under
  the block and lumped to nodes; on D09 and D10 it is applied at the deck node nearest midspan.
* Self-weight of every part (CAD volume x density) plus a glue allowance (lap area x 0.3 mm x 1.3 × 0.95 g/cm3) is
  included. Ballast and rope pre-tension are point loads.
* First-failure criterion: the predicted failure load is the test load at which any checked component reaches
  utilisation 1.0. Working load = failure load / 2.5.

## Materials
See `bridgelib/materials.py` and section 2 of the engineering report. The key assumptions are effective hot-glue lap
shear 1.0 MPa, skewer cross-grain shear 15 MPa (106 N per 3 mm pin in single shear), and craft-stick strengths at about
40 % of clear birch.

## Structure
* Truss members are pin-jointed bars. Web axial stiffness includes two glue laps in series (G = 20 MPa, 0.3 mm film).
  Chord EA is reduced by 10 % for splice slip.
* The deck braces the top chord: its out-of-plane buckling is prevented, and in-plane buckling is checked between nodes.
* The bottom chord is braced laterally at every strut (lateral buckling between struts is checked).
* Web buckling: Euler, weak axis, K = 1.0 over the clear length between chords.
* Chord tension at a butt splice: one ply carries all the force.
* Box beams (D09, D10): beam elements; capacity = combined axial + biaxial bending with 50 % of the flange effective
  in tension at splices; glue-seam shear flow for shear and torsion.
* Bearings, rollers and slider pads are compression-only; strings are tension-only; both are re-solved at every load
  step. Supports are stiff links to ground so their reactions can be checked.
* Hinges at merged nodes (D07): the pin force is the vector sum of the member forces from one segment.
* The deflection band scales every member's stiffness by 0.75 and 1.30.

## Mechanisms
* Opening torque = d(potential energy)/d(crank angle) + 15-25 % friction. Horizontal mechanisms add rolling, bearing or
  pad friction (coefficients in each design file).
* Kinematics are rigid-body poses of the CAD groups. Winch lines are straight lines between attachment points.
* D07 follows a prescribed fold schedule; D09 rotates rigidly about the tilt axis.

## Geometry checks
* Interference: every part pair at opening fractions 0, 0.5 and 1 (D07 at eight fold positions). Contact under 1 mm3
  is allowed. Documented exceptions: strings on printed parts, printed supports on abutments, skewers through drilled holes.
* Boat envelope: x = 65-185 mm, from the water (z = -150) to z = +30 mm, any y.
