# Rose lamp shade

**Version 1** (latest) · [version history](VERSIONS.md)

A shade for a hanging lamp: a tall rose bloom made only of petals, 13 of them, closed at the bottom and
open at the top. It is printed in a black/red dual-colour silk PLA upside down (standing on its petal tips)
with a one-line wall and **no supports**. It hangs on three strings from a small ring on the lampholder,
so the bulb goes in through the open top.

![Rose lamp shade](renders/day.jpg)

| Light on | String hole | From below |
|---|---|---|
| ![night](renders/night.jpg) | ![detail](renders/detail.jpg) | ![below](renders/below.jpg) |

## How it is made

- **Petals like a real flower:** all 13 petals have the same shape. Like the organs of a flower they
  start one after the other, each turned by the golden angle (137.5°) from the one before, a little
  further inside and a little higher up. This makes the spiral overlap of a rose. Each petal is narrow at
  its base, widest at about three quarters, cupped across, and its margins roll outward toward the tip,
  which gives the pointed petal tips of a rose bud. At the bottom the petals meet in a point, like where a
  rose turns into its stem: the bloom is closed.
- **Printable without supports:** printed upside down, the petal tips (the rim) stand on the bed, and the
  closed point is the top of the print. No surface leans more than 58° from vertical (70° printed cleanly
  in the overhang test, so there is room for other filaments); the inside of the point closes in its own
  cone, so there is no flat ceiling to support.
- **One line thin:** the wall is one printed line (0.5 mm), measured sideways in each layer, so it stays
  one line however steep the surface is. Two lines along the petal edges and where an edge stands out
  sideways (dark outlines with the light on; about 8 % more filament), at the foot on the bed, at the
  point and around the string holes.
- **Light to the tips:** the bulb's glowing part is taken as a sphere 4 cm across, not a point. Every
  point of the inside wall, from the closed point up to the petal tips, sees some part of it directly
  (checked in generate.py, which stops if any of the wall is in shadow), so the whole bloom glows.
- **Hanging:** the hanger ring (hanger.py, a separate print) has the 29.5 mm hole of a UK B22 lampholder:
  the lampholder's shade ring screws on under it and clamps it. Its three arms end above three 3 mm string
  holes 7 mm below the petal tips (teardrop holes: no bridge in the print). The holes sit where the rim is
  smooth, in the middle of a petal tip. The open top is 111 mm across inside, so an 80 mm globe bulb
  (G80) goes in after the shade hangs; it has 8 mm to the wall all round. Use an LED bulb: PLA softens
  at about 55-60 °C.

## Dimensions (v1)

Height 150 mm (the corolla), widest 146 mm at the petal tips, 111 mm inside the open top, 7 h 53 min,
14.8 m of filament (about 44 g). Hanger ring: 136 mm across, 6 mm high, 45 min, 3.1 m. Print: 0.1 mm
layers (ring 0.2 mm, three walls, 40 % infill), 210 °C (silk PLA, not calibrated yet: run the temperature
tower first), settings in [print/anycubic-vyper.json](print/anycubic-vyper.json) and
[print/notes.txt](print/notes.txt).

## Make it

```sh
make model     # export/rose-lampshade-v1.stl and the string holes for the ring (seconds)
make hanger    # export/rose-lampshade-v1-hanger.stl, the ring on the lampholder
make hanger-gcode  # its G-code
make renders   # renders/*.jpg (Cycles, ~10 min)
make check     # Cura with automatic supports on must add none
make gcode     # G-code for the Anycubic Vyper + settings .txt (make sd: rose and ring)
make pictures  # views, overhang check, sliced layers
make help      # everything else (sd, printed, formats, release)
```

Options: `blender --background --python generate.py -- --help` (petal count, divergence angle, widths,
bulb size and depth, string holes, overhang limit, ...).

![views](renders/views.jpg)
![overhang check](renders/overhangs.jpg)
![sliced layers](renders/layers.jpg)

## Filament

Silk PLA, dual colour black/red (coextrusion), 1.75 mm, 250 g:
https://www.aliexpress.com/item/1005012487133139.html. Each line is half black, half red, so the
colours swirl along the layers; with the light on only the red half lets light through.

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model, renders); generate.py and hanger.py GPL-3.0-or-later.

Inspired by "Anatomy of a miniature rose - Photogrammetry" by Raiz (RaizVR) on Sketchfab
(https://sketchfab.com/3d-models/anatomy-of-a-miniature-rose-photogrammetry-e740eaaf387f4edd806b2d33af554500).
Nothing of it is used: the petals are generated.
