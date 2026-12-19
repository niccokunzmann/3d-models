# Retraction tower

**Version 3** (latest, 2026-12-19) · [version history](VERSIONS.md)

A test print that finds the retraction length that strings least on **thin single-line walls**, the way
the [ivy log lamp shade](../ivy-log-lampshade/) prints. Every level pulls the filament back 1 mm further
before a travel, **8, 9, 10, 11, 12, 13, 14 mm** (the number is on the front), all at 40 mm/s and at the
filament's temperature.

Version 3 is the minimal tower (`tools/test-tower.py`): only what the test needs.

- **Tube:** 20 mm across, one 0.5 mm line; the digits are two lines thick (blobs where a line starts again).
- **Pin:** 6 mm across, solid, 12 mm behind the tube; the nozzle travels to it and back every layer, so the
  strings show in the gap.
- Overhangs are no longer on the tower: they have their own test ([overhang test](../overhang-test/)).

Long retractions pull soft filament far up into the cooler part of the hot end: if the extruder clicks,
a line comes back thin after travels, or the nozzle clogs, stop the print and note the level.

![Retraction tower: front, back, top](renders/views.jpg)

## Results

- **v1 (2 to 8 mm), printed 2026-12-19:** strings and residue at every level, still some at 8 mm.
- **v2 (8 to 14 mm, the big tube):** on the SD card, not printed yet.
- **v3 (8 to 14 mm, minimal):** not printed yet.

The best length (and speed) goes into `calibration/filaments/<filament>.yaml` and the lamp's `print/anycubic-vyper.json`.

## Printing

- `make gcode PRINTER=anycubic-vyper FILAMENT=geeetech-wood-walnut` slices it with `calibration/printers/<printer>.json`
  + `calibration/filaments/<filament>.yaml` and rewrites the retraction per level (`tools/gcode-retract.py`);
  the printer's screen shows "Retract 10 mm" and so on.
- G-code: `export/retraction-tower-v3-8-14mm-40mms-geeetech-wood-walnut-anycubic-vyper.gcode`, about 39 min, 1.0 m (about 3 g) of filament,
  43 mm tall; no supports (`make check`). Other speed: `make gcode SPEED=30`; other lengths: `VALUES` in `generate.py`.
- Results go into `calibration/results/<printer>/<filament>.yaml` ([calibration](../../calibration/README.md)).

![Sliced layers](renders/layers.jpg)

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model), GPL-3.0-or-later (`generate.py`, `Makefile`).
No third-party parts.
