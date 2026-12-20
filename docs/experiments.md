<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 Nicco Kunzmann -->

# Experiment log

What test runs showed: settings, results, timings and the lessons from them, so another session can
pick up without repeating them. Newest first. One entry per experiment; keep the numbers. Decisions
that follow from an experiment also go into [decisions.md](decisions.md); open work into [TODO.md](TODO.md).

Machine for all timings: Qubes AppVM "work", Debian 13, 13 CPU cores, 21 GB RAM, no graphics card
(the Intel Iris Xe stays in dom0). /tmp is a 1 GB tmpfs: put large scratch files under
~/.cache/claude-scratch, not into /tmp.

## 2026-12-20: rose lamp shade v1 (generator tries)
- First try: 13 petals of 56° half width: looked like a tulip (5 broad outer petals cover the rest).
  42° / 38° and a 1.4-1.8 mm step between petals, cupping 3 mm, petal margins rolled out 7 mm toward the
  tip and a bud-like waist: pointed petal tips, reads as a rose bud.
- A deep hip (13 x step) left boxy ledges at the petal bases; a hip 3 steps deep and petals that grow out
  over 30 % of their length fixed it.
- Cura support check: with its default 50° support angle it adds support everywhere (design limit 58°);
  checked at 60°: none.
- G-code lint: "2 mm of line with nothing below" at sharp petal steps (Cura's thin-wall tongues end at a
  different place in each layer). Rounding the edges over 0.8 mm (and normals from a 1.2 mm smoothed
  outline for the inner wall) fixed it: lint OK, inner outline folds 0, max overhang 52°.
- Light check: exaggerated waist (40 mm) + flare (14 mm) puts the petal tips above 135 mm in shadow; the
  chosen shape is lit everywhere from the 4 cm sphere.
- Print: 6 h 21 min, 11.2 m, 1498 layers of 0.1 mm; STL 54 MB (1.08 M triangles).

## 2026-12-20: teapot from a phone video, cleaned up as a turned object

Input: `~/QubesIncoming/personal/` teapot video (light-grey ceramic teapot on a table, good texture around it).
`make scan FPS=8`: 178 frames, 89 kept (sharpest of 2), **89/89 placed**, 17 min in total while other jobs ran.
`tools/scan-ground.py` cut the table and closed the pot (Poisson depth 9): 621 k faces, a clean outline, but
lumpy handle and spout and a dented hidden side.

Clean-up (`make scan-turned`):
- **scan-revolve.py** (30 Taubin steps, round body, mirror averaging): 30 s. Body and lid perfect; handle and spout
  stay lumpy (the scan's own surface).
- **turned-model.py**: rebuilt from the measurements (profile in 120 heights, handle centre line in 36 angle
  steps, spout fitted as a 2nd-order curve with a linear taper). The first try joined the tubes with an EXACT
  boolean: the self-touching handle tube made it drop the body. A voxel remesh (H/320) joins them reliably:
  495 k faces, 20 s.
- Lesson: for a known kind of object, measuring it and rebuilding it gives a far cleaner model than smoothing the
  scan; the scan supplies the sizes and positions. Shapes that are not turned or tube-like (a decorated knob,
  a lid with a hinge) need more by-hand or AI help.

## 2026-12-20: 3D scan of the scooter handlebar from a phone video

Input: `~/QubesIncoming/personal/20261220_130943.mp4`, 22.7 s, 1088 x 1088, 30 fps, hand-held, swings
around the handlebar, stem and display; matte black scooter in front of a red brick wall and paving.
Pipeline: `make scan` (tools/scan.sh: ffmpeg, tools/scan-frames.py, COLMAP 3.10 CPU, OpenMVS 2.4.0 CPU,
tools/scan-clean.py). The machine was also building a flatpak and slicing estimates (load 20-35), so
the times are high.

| Try | Frames kept | Matching | Placed | Dense | Total | Result |
|---|---|---|---|---|---|---|
| 1 | 68 (sharpest of 3, 3/s) | sequential, overlap 15, 8192 features | 13 | resolution 1 | stopped | partial |
| 2 | 136 (sharpest of 2, 6/s) | exhaustive, 4096 features: 15 min | 121 | 121 frames: ETA 35 min | stopped | too slow |
| 3 | 68 (sharpest of 3) | exhaustive, 4096 features | 29 | 29 frames, 1 geometric pass | 9 min | wall + paving |
| 4 | 136 (sharpest of 2) | sequential, overlap 20 + quadratic | 50 | 25 frames | 8 min | wall + paving |

Lessons:
- Frame count decides whether COLMAP finds the camera positions: frames too far apart are lost
  (68 frames: 29 placed; 136: 121 placed). Keeping the sharpest of each group beats taking every n-th.
- A hand-held video swings back and forth: matching only neighbours loses most frames (sequential:
  50 of 136, exhaustive: 121 of 136). Exhaustive costs the square of the frame count.
- The dense step (DensifyPointCloud) costs about 15-20 s per frame under load: give it every second
  placed frame, half resolution (--resolution-level 1; --min-resolution 640 is the floor) and
  --geometric-iters 1.
- Black, plain parts do not reconstruct: all meshes were the brick wall and the ground, the scooter
  is missing. Next video: masking tape or pencil marks on the handlebar, textured paper behind it,
  slower and closer, 30-60 s. For a clamp, caliper measurements decide the fit anyway.
- Defaults now: FPS=5 (sharpest of 2), exhaustive matching with 4096 features, largest model, every
  second frame for the dense step. Expected about 20-25 min on an idle machine (not yet measured).
- A synthetic Blender orbit (dark scene, fine noise texture) gave only 55-430 features per frame and
  no model: test scenes need large, high-contrast texture and light.

## 2026-12-20: faster calibration test prints (filament calibration wizard)

Slices of the wizard's test prints for the Anycubic Vyper (PrusaSlicer inside the flatpak).

- Temperature tower (quarter-round block + pin, 9 levels of 4 mm): PrusaSlicer filled every layer
  solid because the cross-section is under its "solid infill below area" (70 mm²): 36 min 56 s.
  With `--solid-infill-below-area=0`: 22 min 18 s. Small test parts need that option whenever infill
  is lowered, or the infill setting has no effect.
- Retraction tests: the two 10 mm towers 50 mm apart on a 70 x 20 mm plate (27 min, 3.2 g) became one
  D-shaped tower (11 x 7 mm, value of each 3 mm level engraved on the flat front) and a 4 mm pin
  12 mm behind it, joined by a 4 mm strip; no infill. New times come with `make estimates`.
- The level height is a CLI option of filament-calibrator; options a step fixes must go before
  `--extra-slicer-args`, which takes everything after it (the first try printed 1 mm levels).
- Infill is left out (0 %) for temperature, retraction, overhang, bridging, shrinkage, holes/pegs and
  their combined plates; press-fit keeps 15 % because stiffness changes how hard parts press.
- Firmware retraction: the tests vary the length with M207 and G10/G11. Printers without FWRETRACT
  ignore those, so the wizard rewrites them into G1 E moves for every printer not marked as having
  it (all by default). M503 over USB shows an M207 line when the firmware has it.

## 2026-12-20: desktop app start

- Probing D-Bus for an open window with a Gtk.Application and then creating a second one with the
  same id fails ("an object is already exported"): reuse the probe. make flatpak-test did not catch
  it because it starts the app with --server-only and the window test (both skip the probe).
