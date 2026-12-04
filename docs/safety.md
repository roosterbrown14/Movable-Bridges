# Safety

These are small, low-energy models, but building and testing them carries real hazards.

## Building

| Hazard | Precaution |
|---|---|
| Hot-glue burns (EVA at 120-190 °C sticks to skin) | Low-temperature gun where possible; keep a bowl of cold water nearby; never touch fresh glue; silicone finger tips |
| Craft-knife cuts | Cut away from your hand on a mat, several light passes, sharp blade, steel ruler |
| Splinters / flying offcuts | Safety glasses when cutting sticks and skewers; snip skewers inside a bag or box |
| Skewer points | Trim the points off as the first step; store skewers point-down |
| 3-D printer | Never touch the nozzle (200 °C) or bed; ventilate the room; do not leave a print unattended for long |
| Drilling small parts | Hold PLA parts in the drill guide or a clamp, never in your fingers |

## Operating

| Hazard | Precaution |
|---|---|
| Pinch points: gear meshes, hinges, ratchets, rollers, folding joints, telescoping stage ends | Keep fingers out of the mechanism while it moves; operate the crank only; the folding (D07) and telescoping (D10) bridges have the most pinch points |
| Falling ballast (M10 nuts up to about 100 g) | Check that every ballast box is glued or pinned before operating; never stand under a raised counterweight |
| Leaf falling when the pawl is lifted | Always hold the crank before lifting a pawl; lower slowly |
| Strings snapping | Replace any frayed string; never exceed the rated load |

## Load testing

* Never exceed the **working load** (in each README) unless deliberately testing to destruction.
* Destructive tests: put a clear shield or box between you and the bridge, wear safety glasses, keep feet out from
  under the load, and use a bucket that can only fall a short distance (put a cushion or a box under it).
* Remove the load slowly.

## Optional electronics (Arduino automation)

* Use a **5 V, 2 A** current-limited supply (USB charger or wall adapter). Never use a lithium battery pack without
  protection circuitry.
* The **E-stop** is a latching, normally closed mushroom switch with two poles. One pole cuts the motor supply
  directly and the other tells the Arduino. Test it before every session.
* A **1 A polyfuse** protects the wiring. The 28BYJ-48 motors can get warm (40-50 °C) if left energised; the
  firmware switches the coils off when the bridge is closed. Keep motors away from PLA brackets that carry load.
* The automation warns (flashing red light and buzzer) for 3-4 s before any movement. It never opens without a 1 s
  button hold, and it stops at the limit switches or after a travel timeout.
* Lock bolts are **manual**: pull them before an automatic opening, or the motor will stall against them (it will
  then time out and fault).

## Materials

* PLA softens at about 55 °C. Do not leave the bridges in a hot car or in sun behind glass, because the printed load-bearing
  parts will creep.
* Hot-glue joints lose strength above about 40 °C and in the cold (below 5 °C they become brittle).
