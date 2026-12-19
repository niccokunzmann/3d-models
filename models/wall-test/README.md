# Wall test

**Version 1** (latest, 2026-12-19) · [version history](VERSIONS.md)

How thick does a wall of **1, 2, 3 and 4 lines** really print? Four L-shaped walls on small plates, 8 mm
tall. The model is as thick as the slicer lays the lines (outer lines 0.5 mm, inner lines 0.4 mm):
**0.5, 1.0, 1.4 and 1.8 mm**; the number in the corner is the line count.

Measure each L at half height with a caliper, once on the leg that runs along X and once on the leg
along Y (the two axes of the printer can differ). The difference to the model tells how much wider
lines print than planned, and which wall thickness to draw for a given number of lines.

![Wall test: front, three-quarter, top](renders/views.jpg)

## Printing

For each printer and filament: `make gcode PRINTER=anycubic-vyper FILAMENT=geeetech-wood-walnut` slices it with
`calibration/printers/<printer>.json` + `calibration/filaments/<filament>.yaml` + this test's own settings
(in the `Makefile`), and the G-code is named `wall-test-v1-<filament>-<printer>.gcode`.
With the Vyper and the wood PLA: about 23 min, 0.7 m (about 2 g) of filament. It slices with up to four walls and no infill, so each L is pure lines.
All six calibration prints at once: `make -C calibration gcode sd`.

![Sliced layers](renders/layers.jpg)

## Results

Write what you measure into `calibration/results/<printer>/<filament>.yaml` (`make -C calibration new` starts
it), then `make -C calibration report` shows what follows. See [calibration/README.md](../../calibration/README.md).

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model), GPL-3.0-or-later (`generate.py`, `Makefile`).
No third-party parts.
