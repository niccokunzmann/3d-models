# Retraction tower

**Version 1** (latest, 2026-12-18) · [version history](VERSIONS.md)

A test print that finds the retraction length that strings least on **thin single-line walls**, the
way the [ivy log lamp shade](../ivy-log-lampshade/) prints. The [temperature tower](../temperature-tower/)
strung at every temperature although the filament was dry, so this tower prints everything at the best
temperature (195 °C) and changes the **retraction** instead: every 7 mm the printer pulls the filament
back 1 mm further before a travel, **2, 3, 4, 5, 6, 7, 8 mm** (the number is on the front of each level),
all at 40 mm/s. The lamp so far used 6.5 mm at 25 mm/s.

![Retraction tower: front, back, top](renders/views.jpg)

Same shape as the temperature tower (shared generator `tools/test-tower.py`):

| Where | Test | What to look for |
|---|---|---|
| Back | two free pins; the nozzle travels to them and back every layer | strings between pins and tube: fewer = better |
| Front | the retraction length in raised digits (two lines thick) | blobs where the line starts again |
| Whole tube | thin or missing line right after a travel | too much retraction: the filament doesn't come back in time |
| Sides | bumps leaning out at 35° and 45° | as on the temperature tower (all levels at 195 °C here) |

## Results

Not printed yet. The best length (and speed) goes into the lamp's `print/anycubic-vyper.json`.

## Printing

- G-code: `export/retraction-tower-v1-anycubic-vyper.gcode` (`make gcode`); settings in
  `export/retraction-tower-v1-anycubic-vyper.txt`. About 1 h 21 min, 2.5 m (about 8 g) of filament, 50 mm tall.
- 195 °C (first layer 200 °C), 60 °C bed, 0.1 mm layers, no supports (`make check`: Cura's automatic
  support adds none).
- The retraction steps are rewritten into the G-code per level (`tools/gcode-retract.py`); the printer's
  screen shows "Retract 5 mm" and so on. Other speed: `make gcode SPEED=30`; other lengths: `VALUES` in `generate.py`.

![Sliced layers](renders/layers.jpg)

![Overhang check: faces steeper than 45° in red (only the 45° bump, on purpose)](renders/overhangs.jpg)

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model), GPL-3.0-or-later (`generate.py`, `Makefile`).
No third-party parts.
