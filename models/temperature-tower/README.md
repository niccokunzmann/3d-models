# Temperature tower

**Version 2** (latest, 2026-12-19) · [version history](VERSIONS.md)

A test print that finds the best nozzle temperature for **thin single-line walls**, the way the
[ivy log lamp shade](../ivy-log-lampshade/) prints. Every 6 mm the printer goes 5 °C cooler:
**220, 215, 210, 205, 200, 195, 190 °C** (the number is on the front of each level).

Version 2 is the minimal tower (`tools/test-tower.py`, the same as the retraction tower):

- **Tube:** 20 mm across, one 0.5 mm line; the digits are two lines thick (blobs and zits at their edges).
- **Pin:** 6 mm across, solid, 12 mm behind the tube; strings across the gap.
- Squeeze each level gently: a level that cracks along the layers is too cold. Wood PLA gets darker the hotter it prints.
- Overhangs are no longer on the tower: print the [overhang test](../overhang-test/) at the chosen temperature.

![Temperature tower: front, back, top](renders/views.jpg)

## Results

Version 1 (the big tube with overhang bumps), printed 2026-12-18, Geeetech Wood PLA "Black Walnut"):

- **Best: 195 °C**, judged by solidity (layers holding together).
- **Digits (front):** 190 and 195 °C are clean; from 200 °C up the digits get blobs and short strings,
  worst at 205–220 °C. Cooler is cleaner.
- **Overhang bumps (sides):** both the 35° and the 45° bumps are clean only at 195 °C.
- **Strings (back):** many strings and blobs between the pins and the tube at **every** level,
  only a little fewer at the top. The filament was dry, so this is a retraction/travel setting,
  not temperature or moisture: the next test is the [retraction tower](../retraction-tower/).
- The lamp now prints at 195 °C, with 200 °C for the first layer so the plate sticks to the bed
  (the lamp's `print/anycubic-vyper.json`).

| Front (digits) | Back (pins, strings) | Side | Side |
|---|---|---|---|
| ![](photos/v1-front.jpg) | ![](photos/v1-back.jpg) | ![](photos/v1-side-a.jpg) | ![](photos/v1-side-b.jpg) |

## Printing

- `make gcode PRINTER=anycubic-vyper FILAMENT=geeetech-wood-walnut` slices it with `calibration/printers/<printer>.json`
  + `calibration/filaments/<filament>.yaml` and sets the temperature per level (`tools/gcode-temps.py`); the
  printer's screen shows "Tower 215 C" and so on. Other levels: `VALUES` in `generate.py`.
- G-code: `export/temperature-tower-v2-220-190C-geeetech-wood-walnut-anycubic-vyper.gcode`, about 45 min, 1.1 m (about 3 g) of filament,
  43 mm tall; no supports (`make check`).
- Results go into `calibration/results/<printer>/<filament>.yaml` ([calibration](../../calibration/README.md)).

![Sliced layers](renders/layers.jpg)

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model), GPL-3.0-or-later (`generate.py`, `Makefile`).
No third-party parts.
