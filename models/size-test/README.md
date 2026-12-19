# Size test

**Version 1** (latest, 2026-12-19) · [version history](VERSIONS.md)

How big do **5, 10, 15 and 20 mm** come out in X, Y and Z? Instead of four cubes, one stepped block:
steps of 20 × 20, 15 × 15, 10 × 10 and 5 × 5 mm, each 5 mm tall and flush in one corner, so the step
tops are at 5, 10, 15 and 20 mm. Same twelve numbers, a fraction of the filament.

Measure every step's width in **X** (the raised arrow on the lowest step points to +X) and in **Y**, and
the height of each step's top above the bed (Z). The report fits a line through them: the slope is a
scale error (steps per mm of the printer), the offset is how much every outside surface grows
(Cura's `xy_offset` can take it back); in Z a negative offset means a squashed first layer.

![Size test: front, three-quarter, top](renders/views.jpg)

## Printing

For each printer and filament: `make gcode PRINTER=anycubic-vyper FILAMENT=geeetech-wood-walnut` slices it with
`calibration/printers/<printer>.json` + `calibration/filaments/<filament>.yaml` + this test's own settings
(in the `Makefile`), and the G-code is named `size-test-v1-<filament>-<printer>.gcode`.
With the Vyper and the wood PLA: about 16 min, 0.5 m (about 2 g) of filament. It slices like a solid part: two walls and 15 % infill.
All six calibration prints at once: `make -C calibration gcode sd`.

![Sliced layers](renders/layers.jpg)

## Results

Write what you measure into `calibration/results/<printer>/<filament>.yaml` (`make -C calibration new` starts
it), then `make -C calibration report` shows what follows. See [calibration/README.md](../../calibration/README.md).

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model), GPL-3.0-or-later (`generate.py`, `Makefile`).
No third-party parts.
