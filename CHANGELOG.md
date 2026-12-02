# Changelog

## [1.0.0] - 2026-12-02
### Added
- Ten movable bridge designs (single-leaf bascule, double-leaf bascule, vertical lift, centre-pivot swing,
  retractable sliding, rolling bascule, folding Z-fold, balance-beam drawbridge, tilting eyelid, 3-stage telescoping),
  each with parametric CadQuery source, individual part STLs, STEP files, assembled / open / exploded models,
  interactive viewer, general-arrangement drawing, printed-parts sheet, 1:1 templates, cutting diagram, renders,
  numbered assembly-step images, opening animation, BOM (Markdown + CSV) and analysis data/charts.
- `bridgelib`: shared parts library, deck-truss builder, 3-D frame solver with tension/compression-only members,
  capacity checks, energy-method torque, interference and boat-envelope checks, BOM / cutting optimiser, renderers.
- Comparative engineering report, ranking and sensitivity charts.
- Optional Arduino Uno automation: wiring and power diagrams, a 10-profile firmware sketch (compiles without warnings).
- Printable assembly jigs; pytest suite (solver verification, design checks, firmware compilation).
