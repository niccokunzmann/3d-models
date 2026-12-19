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

Printed once (v1, 2026-12-18, Geeetech Wood PLA "Black Walnut"):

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

- G-code: `export/temperature-tower-v1-220-190C-anycubic-vyper.gcode` (`make gcode`); settings in
  `export/temperature-tower-v1-220-190C-anycubic-vyper.txt`. About 1 h 48 min, 2.6 m (about 8 g) of filament, 50 mm tall.
- No supports (`make check`: Cura's automatic support adds none).
- The temperature steps are `M104` commands at the start of each level (`tools/gcode-temps.py`);
  the printer's screen shows "Tower 215 C" and so on. Other levels: `make gcode TEMPS=230,225,220`.

![Sliced layers](renders/layers.jpg)

![Overhang check: faces steeper than 45° in red (only the 45° bump, on purpose)](renders/overhangs.jpg)

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model), GPL-3.0-or-later (`generate.py`, `Makefile`).
No third-party parts.
