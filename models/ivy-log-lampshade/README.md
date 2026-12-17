# Ivy log lamp shade

**Version 1** (latest, 2026-12-17) · [version history](VERSIONS.md)

A lamp shade for a standing lamp: a broken-off log with real bark relief and three ivy vines
(51 leaves) climbing up a bent, knotty trunk. The top is splintered like snapped wood, with leaves
growing past the break; the bottom edge has pieces broken out of it down to the lampholder, and the bottom plate is
dented in under them so the log does not sit on a plain disc. Designed for **wood PLA**:
one single printed line as the wall, no supports, open at the top.

| Day | Night | Detail | Bottom |
|---|---|---|---|
| ![](renders/day.jpg) | ![](renders/night.jpg) | ![](renders/detail.jpg) | ![](renders/bottom.jpg) |

### Print checks

Shape from three sides (`renders/views.jpg`):

![Front, back and top view](renders/views.jpg)

Seen from below; faces steeper than 45° (which would need support) would show in red.
Only 0.008 % of the surface is, in specks too small to show (`renders/overhangs.jpg`):

![Overhang check from below](renders/overhangs.jpg)

Toolpaths from the G-code at 0.3, 1.7, 12.1, 100.1 and 190.1 mm: the solid bottom plate,
the notches, one single wall line, and the pieces of the broken top (`renders/layers.jpg`):

![Sliced layers](renders/layers.jpg)

## Dimensions (checked by `generate.py`)

- Log 178–199 mm high (broken top), leaves reach 210 mm; a bent, wavy log with knots; max width about 75 mm
- **Max circumference 238.6 mm** (limit 250 mm), measured along the wall of the longest slice
- Overhangs at most **40°** from vertical on the surface and **41°** along the edges of the
  broken parts (the bottom notches are separate pointed arches with sides at most 28°): prints
  without supports. The wall is one connected piece; nothing starts in mid-air
- Leaf veins start where the stalk joins the blade, like on a real ivy leaf
- No leaf is cut off at the bottom; at the top, leaves and vine tips grow past the break
- Bottom plate 1.6 mm with a **29.5 mm hole for a standard UK B22 (bayonet) lampholder**:
  slide it over the lampholder skirt and screw the shade ring down on it.
  (UK shades use a 29 mm hole; +0.5 mm because printed holes come out small.
  For a European E27 lamp use `--hole 42`.)
- At least 6.5 mm between the wall and a G45 bulb

## Printing

- Filament: **[Geeetech Wood PLA, colour "Black Walnut"](https://www.aliexpress.com/item/1005005940139442.html)** (1.75 mm, AliExpress), nozzle 185–210 °C.
  Hotter printing makes wood PLA darker; the renders use the spool colour (~#937F5F)
- Printer: Anycubic Vyper (0.4 mm nozzle, 245 × 245 × 260 mm); file `export/ivy-log-lampshade-v1.stl` (mm)
- **Not vase mode**: the broken top and the notches split some layers into several pieces,
  which spiral vase mode can't print. Print normally with the wall as one line:
  - Wall Line Count **1**, Wall Line Width **0.5 mm** (the model wall is 0.5 mm), Print Thin Walls on
  - Infill **0 %**, Top/Bottom Thickness **0.8 mm** (makes the 1.6 mm plate solid)
  - Layer height 0.2 mm, outer wall 25–35 mm/s, no supports, **skirt, not brim**: the solid
    plate holds the part down, and a brim would run into the notches
- `export/ivy-log-lampshade-v1-anycubic-vyper.gcode` is sliced with Cura 5.14 for the Anycubic Vyper with these
  settings (2 h 49 min, 10.6 m filament); Cura generates no support for it even with supports on
- Wood PLA can clog a 0.4 mm nozzle: print it hot enough and don't let it sit in the hot nozzle

## Safety

Wood PLA softens at about 55–60 °C. Use **LED bulbs only**, small ones (e.g. G45 B22 LED,
≤ 4 W), not an A60 pear bulb (too close to the wall). Check the shade temperature after
an hour of use.

## Rebuild / change it

```sh
blender --background --python "$PWD/generate.py" -- --height 200 --hole 29.5
blender --background --python "$PWD/generate.py" -- --help
```

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model, renders); `generate.py` GPL-3.0-or-later.

Third-party parts:

- "Bark Brown 02" by Rob Tuytel, Poly Haven (https://polyhaven.com/a/bark_brown_02),
  CC0-1.0. Displacement map used as bark relief (high-pass filtered, scaled).
- "Ivy Leaf" by JonathanCGI (https://sketchfab.com/3d-models/ivy-leaf-1d368a5519a3410c94d962c3e5028ce6),
  licensed CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/). Modified: the leaf
  outline is extracted, shortened at the stalk, scaled and embossed into the shade.

Files that contain these parts are licensed `CC-BY-SA-4.0 AND CC0-1.0 AND CC-BY-4.0` (see REUSE.toml).
