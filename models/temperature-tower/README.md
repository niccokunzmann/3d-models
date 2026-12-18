# Temperature tower

**Version 1** (latest, 2026-12-18) · [version history](VERSIONS.md)

A test print that finds the best nozzle temperature for **thin single-line walls**, the way the
[ivy log lamp shade](../ivy-log-lampshade/) prints. A thin tube (one 0.5 mm line) stands on a solid
plate; every 7 mm the printer goes 5 °C cooler: **220, 215, 210, 205, 200, 195, 190 °C** (the number
is on the front of each level). Same print settings as the lamp (0.1 mm layers).

![Temperature tower: front, back, top](renders/views.jpg)

Each level has the same tests:

| Where | Test | What to look for |
|---|---|---|
| Front | the temperature in raised digits (two lines thick) | blobs and zits at the digit edges |
| Back | two short stripes two lines thick (like the lamp's dark fissures) | blobs where the extra line starts and stops |
| Back | two free pins; the nozzle travels across the gap every layer | strings between pins and tube |
| Right | a bump leaning out at 35° (the lamp's limit) | droopy or curled lower edge |
| Left | a bump leaning out at 45° | if this is clean, the lamp could lean more |
| Whole tube | held against a lamp | bright pinholes, gaps between layers |
| Whole tube | squeeze each level gently | a level that cracks along the layers is too cold |
| Whole tube | colour | wood PLA gets darker the hotter it prints |

## Results

Not printed yet. Results go here, and the best temperature goes into the lamp's
`print/anycubic-vyper.json`.

## Printing

- G-code: `export/temperature-tower-v1-anycubic-vyper.gcode` (`make gcode`); settings in
  `export/temperature-tower-v1-anycubic-vyper.txt`. About 1 h 48 min, 2.6 m (about 8 g) of filament, 50 mm tall.
- No supports (`make check`: Cura's automatic support adds none).
- The temperature steps are `M104` commands at the start of each level (`tools/gcode-temps.py`);
  the printer's screen shows "Tower 215 C" and so on. Other levels: `make gcode TEMPS=230,225,220`.

![Sliced layers](renders/layers.jpg)

![Overhang check: faces steeper than 45° in red (only the 45° bump, on purpose)](renders/overhangs.jpg)

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model), GPL-3.0-or-later (`generate.py`, `Makefile`).
No third-party parts.
