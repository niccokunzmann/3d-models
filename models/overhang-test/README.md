# Overhang test

**Version 1** (latest, 2026-12-19) · [version history](VERSIONS.md)

From which angle does a wall need support? A flat test, so it costs little filament and time: two rows
of small fins on a thin plate, each fin leaning back at **30, 35, 40 … 70°** from vertical, with the
angle printed in front of it.

- **Front row: one line thick** (0.5 mm), the way the lamp shades print.
- **Back row: four lines thick** (1.8 mm), like the wall of a solid part.

Every fin is 10 mm long along its slope. Look at each fin from the side and from below: the steepest
angle whose underside is still smooth is the limit; write `ok`, `rough`, `droops` or `failed` per angle.
The lamp so far assumes 35°. The fins lean towards the back of the printer; if the fan blows from one
side, a second print turned by 90° shows whether the direction matters.

![Overhang test: front, three-quarter, top](renders/views.jpg)

Red: faces steeper than 45° from vertical (on purpose here):

![Overhang check](renders/overhangs.jpg)

## Printing

For each printer and filament: `make gcode PRINTER=anycubic-vyper FILAMENT=geeetech-wood-walnut` slices it with
`calibration/printers/<printer>.json` + `calibration/filaments/<filament>.yaml` + this test's own settings
(in the `Makefile`), and the G-code is named `overhang-test-v1-<filament>-<printer>.gcode`.
With the Vyper and the wood PLA: about 36 min, 0.8 m (about 2 g) of filament. The support check is skipped (`CHECK := no`): the fins need overhangs on purpose.
All six calibration prints at once: `make -C calibration gcode sd`.

![Sliced layers](renders/layers.jpg)

## Results

Write what you measure into `calibration/results/<printer>/<filament>.yaml` (`make -C calibration new` starts
it), then `make -C calibration report` shows what follows. See [calibration/README.md](../../calibration/README.md).

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model), GPL-3.0-or-later (`generate.py`, `Makefile`).
No third-party parts.
