# Assembly guide (techniques common to all ten bridges)

Each design's README has its own numbered assembly steps with images. This page explains the techniques
they all use. Read it once before you start.

## 1. Tools and consumables

| Item | Notes |
|---|---|
| Low-temperature mini glue gun (7 mm sticks) | Low-temp (about 120 C) EVA is kinder to PLA and fingers; full-temp glue is stronger but softens PLA |
| Craft knife + steel ruler + cutting mat | Score each stick 4-5 times from both faces; do not try to cut in one pass |
| Flush cutters / side snips | Fast for skewers and square cuts on sticks |
| 3.2 mm drill bit (pin vise or drill) | For holes through PLA hubs and laminated stick beams |
| Printed jigs | [`jigs/`](../jigs/): cutting guide, girder spacers (print 3), drill guide |
| Baking paper, masking tape | Lay over the 1:1 template so glue does not stick to the paper |
| Fine sandpaper (240) | Square stick ends, fit slider pads, clean PLA bores |
| Petroleum jelly | Every printed part that rotates or slides |
| Safety glasses | Required when cutting sticks and skewers (splinters fly) |

## 2. Standard stock and cutting

* **Craft sticks** 114 x 10 x 2 mm. Square-cut pieces come from the middle 104 mm (the rounded ends are discarded).
  Deck planks are half sticks that keep one rounded end.
* **Skewers** 3 x 300 mm. Trim 8 mm off each end (point and butt), leaving 284 mm usable.
* Each design's **cutting diagram** (`drawings/cutting_diagram.png`) and **cutting list** (`bom/cutting_list.csv`)
  show which pieces come from which stick, with 1 mm kerf.
* Use the **cutting guide** jig: drop a skewer stop pin into the hole at the required length and slide the stick
  against it. There are knife slots for 90, 45 and 30 deg. Angled web ends are marked directly from the 1:1 template.
* Sort sticks before you start. Use the straightest, knot-free ones for chords; slightly curved ones are fine for
  deck planks and short webs.

## 3. Gluing

Hot glue is the weakest link in every design (see the engineering report). These habits roughly double the
effective strength compared with a careless joint:

1. **Clean, dry, warm surfaces.** Wipe off dust. A joint glued on a cold table chills before it wets the wood.
2. **Cover the whole overlap.** Run a zig-zag bead over the full lap, not a dot. The analysis assumes only 50 %
   effective coverage of a 2 MPa glue.
3. **Press immediately and hold for 20-30 s.** Squeeze-out should appear on both edges.
4. **Never load a joint for 5 minutes**, and wait 30 minutes before any load test.
5. **Stagger the butt joints** in laminated chords and beams. The template shows where each ply's joints go;
   no two plies may have a joint within 20 mm of each other.
6. **Gluing to PLA:** roughen the PLA face with sandpaper first. Use the low-temp gun on thin PLA parts.

## 4. Building a girder on the template (truss designs D01-D08)

1. Print `drawings/girder_template_1to1.pdf` at **100 % / actual size** (not "fit to page") and check the 100 mm
   scale bar with a ruler. Tape the pages together using the alignment crosses (10 mm overlap).
2. Tape baking paper over the template.
3. Lay the **inner chord ply** sticks on the chord lines, glue the joints, then glue the **outer ply** on top with
   its joints staggered.
4. Glue the **webs**. Webs alternate between the two faces of the chords: odd-numbered webs on one face and
   even-numbered on the other (the template labels each piece with its part id). Never glue two webs on the same
   face at the same node.
5. Build the second girder as a mirror image (webs on the opposite faces).

## 5. Joining girders, deck and bracing

1. Stand both girders upside down in three **girder spacers** (49 mm chord centres, 57 mm outside).
2. Glue the **deck planks** across the top chords, edge to edge and square. Check squareness with a set square every 5 planks.
3. Turn the span over. Glue a **skewer strut** under (or, on D05 and D07, on top of) every bottom node.
4. **String bracing:** tie each string with a **clove hitch** round the chord at the node, pull it snug but not tight
   (it should not bow the chords), lock it with a dab of glue, and trim the tail to 5 mm.

## 6. Printed parts

* Default settings: 0.2 mm layers, 3 walls, 25 % infill, PLA, no supports unless the part list says otherwise.
  Gears, pawls, pins and rollers use 40-100 % infill (see each design's printed-parts table).
* Bores are printed at 3.4 mm (running fit for a 3.0 mm skewer) or 3.1 mm (press / glue fit). Clean them with a
  3.2 mm drill bit by hand if a skewer will not pass.
* Lay out all printed parts flat on the bed. Every part fits a 245 mm cube.
* Grease every running bore, slide and gear mesh with petroleum jelly.

## 7. Pins and drilled holes

* Skewer pins through printed parts are **stubs**: they never cross the inside of a truss.
* Where a pin passes through a laminated stick beam (D08 balance beams), drill 3.2 mm with the drill guide
  *after* the glue has set, keeping at least 6 mm from the beam ends.

## 8. Final checks before operating

* Operate by hand slowly through the full travel twice and watch for rubbing, string snags or gear skipping.
* Check that the open bridge clears a 90 x 180 mm card "boat" held in the channel.
* Check that every lock engages fully when closed.
