# eye-shapes

**Version 1** (latest) · [version history](VERSIONS.md)

Ten eye shapes for facial expressions, redrawn from a pencil sketch. Each is a pair: the eye as drawn
(right) and its mirror image (left), in 5, 6, 7, 8, 9 and 10 mm.

![Table of the eye shapes: one row per shape, one column per size](renders/table.jpg)

- [export/eye-shapes-v1.svg](export/eye-shapes-v1.svg): in real millimetres, fits on A4 (print at 100 %).
- The size is the longer side of one eye; for the eye with lashes it is the round part.
- Every eye is one closed path without strokes or transforms, ready to extrude or cut. The ids are
  `<shape>-<size>mm-left` and `-right`; table lines and labels are in their own groups (`table`, `labels`).
- The closed eye and the lashes are thicker than in the sketch, about 0.5 mm at the 5 mm size.
- Swapping left and right gives another expression, e.g. slanted: sad becomes angry.

Other sizes: change `SIZES` in [generate.py](generate.py), then `python3 generate.py <output.svg>`.

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0; `generate.py`: GPL-3.0-or-later.
