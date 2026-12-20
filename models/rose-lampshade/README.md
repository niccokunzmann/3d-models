# Rose lamp shade

**Version 1** (latest) · [version history](VERSIONS.md)

A lamp shade for a standing lamp: a tall rose bud made only of petals, 13 of them, printed in a black/red
dual-colour silk PLA upside down (the petal tips on the bed) with a one-line wall and **no supports**.

![Rose lamp shade](renders/day.jpg)

| Light on | Detail | From above |
|---|---|---|
| ![night](renders/night.jpg) | ![detail](renders/detail.jpg) | ![top](renders/top.jpg) |

## How it is made

- **Petals like a real flower:** all 13 petals have the same shape. Like the organs of a flower they
  start one after the other, each turned by the golden angle (137.5°) from the one before, a little
  further inside and a little higher up. This makes the spiral overlap of a rose. Each petal is narrow at
  its base, widest at about three quarters, cupped across, and its margins roll outward toward the tip,
  which gives the pointed petal tips of a rose bud. The bottom is petals too: each one starts at the lampholder ring, and they overlap like scales around it.
- **Printable without supports:** printed upside down, every petal reaches the rim on the bed and grows
  up from there to where it starts at the lampholder ring; the lampholder mount is a cone at the top of the print.
  No surface leans more than 58° from vertical (70° printed cleanly in the overhang test, so there is
  room for other filaments).
- **One line thin:** the wall is one printed line (0.5 mm), measured sideways in each layer, so it stays
  one line however steep the surface is. Two lines along the petal edges make them show as dark outlines
  with the light on (about 8 % more filament); also two lines at the foot on the bed and around the mount.
- **Light to the tips:** the bulb's glowing part is taken as a sphere 4 cm across, not a point. Every
  point of the inside wall, up to the petal tips, sees some part of it directly (checked in
  generate.py, which stops if any of the wall is in shadow), so the whole bloom glows.
- **Fits a UK lamp:** 29.5 mm hole for a B22 bayonet lampholder (the shade ring clamps the cone); room for
  an 80 mm globe bulb (G80) with at least 8 mm to the wall, and the open top is wide enough to put the
  bulb in. Use an LED bulb: wood PLA softens at about 55-60 °C.

## Dimensions (v1)

Height 150 mm (the corolla), widest 145 mm at the petal tips, 127 mm across the rim, 111 mm inside the
rim; hole 29.5 mm. 11.2 m of filament (about 33 g), 6 h 21 min. Print: 0.1 mm layers, 210 °C (silk PLA,
not calibrated yet: run the temperature tower first), settings in
[print/anycubic-vyper.json](print/anycubic-vyper.json) and [print/notes.txt](print/notes.txt).

## Make it

```sh
make model     # export/rose-lampshade-v1.stl (seconds)
make renders   # renders/*.jpg (Cycles, ~10 min)
make check     # Cura with automatic supports on must add none
make gcode     # G-code for the Anycubic Vyper + settings .txt
make pictures  # views, overhang check, sliced layers
make help      # everything else (sd, printed, formats, release)
```

Options: `blender --background --python generate.py -- --help` (petal count, divergence angle, widths,
bulb size, hole, overhang limit, ...).

![views](renders/views.jpg)
![overhang check](renders/overhangs.jpg)
![sliced layers](renders/layers.jpg)

## Filament

Silk PLA, dual colour black/red (coextrusion), 1.75 mm, 250 g:
https://www.aliexpress.com/item/1005012487133139.html. Each line is half black, half red, so the
colours swirl along the layers; with the light on only the red half lets light through.

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model, renders); generate.py GPL-3.0-or-later.

Inspired by "Anatomy of a miniature rose - Photogrammetry" by Raiz (RaizVR) on Sketchfab
(https://sketchfab.com/3d-models/anatomy-of-a-miniature-rose-photogrammetry-e740eaaf387f4edd806b2d33af554500).
Nothing of it is used: the petals are generated.
