# Printable assembly jigs (all bridges)

![jigs](jigs_preview.png)

| Jig | File | Use | Print |
|---|---|---|---|
| Cutting guide | [`stl/cutting_guide.stl`](stl/cutting_guide.stl) | Craft stick lies flat in the 10.6 mm channel. Drop a skewer stop pin in the hole for the length you need (20-110 mm, every 5 mm). Knife slots at 90, 45 and 30 deg | 0.2 mm, 3 walls, 25 %, flat |
| Girder spacer (print 3) | [`stl/girder_spacer.stl`](stl/girder_spacer.stl) | Holds two girders upside down at 49 mm chord centres (57 mm deck) while you glue the deck planks | 0.2 mm, 3 walls, 25 %, flat |
| Drill guide | [`stl/drill_guide.stl`](stl/drill_guide.stl) | Square 3.2 mm holes through printed hubs and laminated stick beams (D08 balance beams) | 0.2 mm, 3 walls, 40 % |

STEP files are in [`step/`](step/); the parametric source is [`source/make_jigs.py`](source/make_jigs.py), which uses `bridgelib/pla.py`.

The 1:1 girder templates (paper, not printed in PLA) are in each design's `drawings/girder_template_1to1.pdf`.
