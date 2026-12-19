# Fit test

**Version 1** (latest, 2026-12-19) · [version history](VERSIONS.md)

How much gap do two printed parts need to fit together? A block with a **tapered slot** (a long
triangle, open at the front, closed at the back) and a **wedge** with the same taper. Push the wedge
in by hand until it is firm, then read the scale on the wedge's top **where it meets the block's front
edge**:

| Reading | Meaning |
|---|---|
| **+1** | the prints come out too big: give the model 1 mm more gap (0.5 mm per side) for the parts to just touch |
| **0** (the longest mark) | the prints are exact |
| **−1** | the prints come out too small |

The taper is 1:20 per side (the width changes 0.1 mm per mm of length), so 0.1 on the scale is 1 mm of
travel: easy to read to about 0.05 mm. For a sliding fit add about 0.2 mm to the reading, for a press fit
use the reading itself.

- **It does not bend open:** the slot is closed at the back and has a floor; the side walls are 5 mm, with
  three walls and 30 % infill.
- **No jumps across the slot:** the block has no engraving, so every layer of it is one piece and the
  nozzle never travels over the slot (strings there would spoil the fit). `tools/gcode-keepout.py` checks
  every G-code for it: no travel move may cross the slot above its floor.
- **No elephant foot:** the wedge's bottom edges are chamfered, and the slot starts above the floor.
- **Getting it out:** the wedge stands 1 mm above the block; or push it up through the hole in the floor.
- Optional: measure the wedge's width at its back end (model 11.2 mm) and the slot at its entry
  (model 10.0 mm) to tell outside and inside sizes apart.

![Fit test: side, three-quarter, top](renders/views.jpg)

## Printing

For each printer and filament: `make gcode PRINTER=anycubic-vyper FILAMENT=geeetech-wood-walnut` slices it with
`calibration/printers/<printer>.json` + `calibration/filaments/<filament>.yaml` + this test's own settings
(in the `Makefile`), and the G-code is named `fit-test-v1-<filament>-<printer>.gcode`.
With the Vyper and the wood PLA: about 29 min, 1.1 m (about 3 g) of filament. It slices with three walls and 30 % infill; `make gcode` also runs the keep-out check.
All six calibration prints at once: `make -C calibration gcode sd`.

![Sliced layers](renders/layers.jpg)

## Results

Write what you measure into `calibration/results/<printer>/<filament>.yaml` (`make -C calibration new` starts
it), then `make -C calibration report` shows what follows. See [calibration/README.md](../../calibration/README.md).

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model), GPL-3.0-or-later (`generate.py`, `Makefile`).
No third-party parts.
