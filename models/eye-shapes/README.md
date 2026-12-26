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

## Eyes on pegs (safety eyes for crochet toys)

Six of the shapes (round, lashes, half closed, slanted, closed, cross) as 3D models: domed in front, flat at
the back, on a barbed peg for a click-on washer. The peg is 12 mm long and 4 mm at its widest place.

![The eyes from the front, as worn](renders/pegs-front.jpg)
![The eyes from behind, as they lie on the printer](renders/pegs-print.jpg)

- `make model` writes one STL per shape and size (a left and a right eye) and one with all of them.
  `make plate SIZES=5,8,10` lays out one pair of every shape in these sizes on one bed.
- They print without support: the peg lies on the bed and the eye stands up at its end. So the peg has a flat
  side and sits at the edge of the eye, not in its middle.
- The half closed and slanted eyes stand on their lid; the eye with lashes is turned so the lashes point up.
- Closed eye and cross are at least 1.6 mm thick, lashes 0.9 mm. A larger cross has a small rib to the peg.
- Not test-printed yet: the fit of the washer and the strength of the peg are untested.

**Not for toys for small children** until the pegs are tested: a small eye that breaks off can be swallowed.

## Credits

Own work: © 2026 Nicco Kunzmann, CC-BY-SA-4.0; `generate.py`, `pegs.py`: GPL-3.0-or-later.
