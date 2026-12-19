# Ivy log lamp shade

**Version 4** (latest, 2026-12-19) · [version history](VERSIONS.md)

A lamp shade for a standing lamp: an oak log with deep bark fissures and ivy winding up around it
(38 big leaves, twice the size of v2, each on a stalk of one thickness from the vine to the leaf). The top is cut straight and
no leaf or fissure is cut off there; the bottom edge is closed all round. Wide enough to get a hand inside to fix it to the lamp. Designed for
**wood PLA**: a wall one printed line thin, two lines in the deepest fissures so they show dark
when the lamp is on; no supports, open at the top.

| Day | Night | Detail | Bottom |
|---|---|---|---|
| ![](renders/day.jpg) | ![](renders/night.jpg) | ![](renders/detail.jpg) | ![](renders/bottom.jpg) |

### Printed (v2, Geeetech Black Walnut wood PLA, lit)

| Lit | Dark fissures | Leaves |
|---|---|---|
| ![](photos/v2-lit.jpg) | ![](photos/v2-lit-fissures.jpg) | ![](photos/v2-lit-leaves.jpg) |

### Print checks

Shape from three sides (`renders/views.jpg`):

![Front, back and top view](renders/views.jpg)

Seen from below; faces steeper than 45° (which would need support) would show in red.
Only 0.003 % of the surface is, in specks too small to show (`renders/overhangs.jpg`).
`make check` slices it with Cura's automatic support switched on: Cura generates none.

![Overhang check from below](renders/overhangs.jpg)

Toolpaths from the G-code at several heights: the solid bottom plate, the closed bottom edge,
the wall (two lines where the fissures are deepest) and the straight top
(`renders/layers.jpg`):

![Sliced layers](renders/layers.jpg)

## Shape and dimensions (checked by `generate.py`)

- **90 mm wide at the bed**, widening unevenly (like a root flare, not round) to **110 mm** at
  about 50 mm height, then about 110 mm up to the top; bumps and bark reach 116 mm
- **220 mm high with a straight top**; leaves and dark fissures end below it, none is cut off
- Shaped like a real trunk: the irregularity runs along the log (long grooves following the
  grain, a slow spiral twist, an off-round cross-section, branch knots), nothing waves up and down
- **Oak bark**: long, deep fissures between flatter plates
- Wall 0.5 mm (one line); **1.0 mm (two lines) in the deepest 7 % of the fissures**: they let less
  light through and show as dark streaks when the lamp is on (+7.5 % filament)
- Every surface leans at most **35°** from vertical (40° in v1, stricter so that Cura adds no
  support anywhere); the wall is one connected piece, nothing starts in mid-air
- Leaf stalks keep one thickness from the vine until they reach the leaf; leaf veins start where the
  stalk joins the blade; no leaf is cut off at the bottom
- Bottom plate 1.6 mm with a **29.5 mm hole for a standard UK B22 (bayonet) lampholder**:
  slide it over the lampholder skirt and screw the shade ring down on it
  (`--hole 42` for a European E27 lamp)
- At least 24 mm between the wall and a G45 bulb

## Printing

- Filament: **[Geeetech Wood PLA, colour "Black Walnut"](https://www.aliexpress.com/item/1005005940139442.html)** (1.75 mm, AliExpress), nozzle **195 °C** (first layer 200 °C; the best level of the [temperature tower](../temperature-tower/)), bed 60 °C
- Printer: Anycubic Vyper (0.4 mm nozzle, 245 × 245 × 260 mm)
- Download the STL or 3MF (to print) and the GLB (to view, with the wood colour) from the
  [GitHub release](https://github.com/niccokunzmann/3d-models/releases/tag/ivy-log-lampshade-v4)
- `export/ivy-log-lampshade-v4-anycubic-vyper.gcode` (`make gcode`): **0.1 mm layers**,
  wall line count 2 with 0.5 mm lines (Cura prints one line where the wall is 0.5 mm and two where
  it is 1.0 mm), 0 % infill, 0.8 mm top/bottom, skirt (no brim), no supports, vase mode off;
  retraction 8 mm at 40 mm/s (the [retraction tower](../retraction-tower/)'s maximum without holes);
  11 h 16 min, 19.5 m (about 58 g) filament. All settings: `export/ivy-log-lampshade-v4-anycubic-vyper.txt`
  and `print/anycubic-vyper.json`
- In the Cura window set the same: layer height 0.1 mm and wall line count 2
- Wood PLA can clog a 0.4 mm nozzle: print it hot enough and don't let it sit in the hot nozzle

## Safety

Wood PLA softens at about 55–60 °C. Use **LED bulbs only**, small ones (e.g. G45 B22 LED,
≤ 4 W). Check the shade temperature after an hour of use.

## Rebuild / change it

```sh
make help          # all steps
make model         # STL (about 1 min)
make renders       # STL, .blend and renders (about 10 min)
make check gcode   # support check with Cura, G-code + settings
make sd            # copy the G-code to the top of the SD card (the Vyper does not read folders)
make formats       # STL + 3MF (printing) and GLB (viewing, wood colour)
make release       # attach STL, 3MF, GLB, G-code and settings to the GitHub release
make sketchfab     # upload the GLB to Sketchfab as a draft (links to the release)
blender --background --python "$PWD/generate.py" -- --help    # all shape options
```

The trunk, bark and wall-thickness code is shared in [`tools/treelib.py`](../../tools/treelib.py).

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0 (model, renders); `generate.py` GPL-3.0-or-later.

Third-party parts:

- "Jolcham Oak Bark 01" by Charlotte Baglioni, Poly Haven (https://polyhaven.com/a/jolcham_oak_bark_01),
  CC0-1.0. Displacement map used as the bark relief (smoothed along the grain, plates flattened, scaled).
- "Ivy Leaf" by JonathanCGI (https://sketchfab.com/3d-models/ivy-leaf-1d368a5519a3410c94d962c3e5028ce6),
  licensed CC-BY-4.0 (https://creativecommons.org/licenses/by/4.0/). Modified: the leaf
  outline is extracted, cut where the blade starts (the stalk is drawn on its own), scaled and
  embossed into the shade.
- "Bark Brown 02" by Rob Tuytel, Poly Haven (https://polyhaven.com/a/bark_brown_02), CC0-1.0:
  the bark of v1, still in `sources/` (`--bark bark_brown_02_disp_2k.png`).

Files that contain these parts are licensed `CC-BY-SA-4.0 AND CC0-1.0 AND CC-BY-4.0` (see REUSE.toml).
