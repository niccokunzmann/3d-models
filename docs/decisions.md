<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 Nicco Kunzmann -->

# Decision log

Decisions made while building this repository with Claude Code, newest first, with the reason.
Agents add an entry for every decision that is not obvious from the code (a choice between options,
an assumption, a rule from the user). The user's own words are quoted where they set a rule.

## 2026-12-26: eyes on pegs: peg lying on the bed, at the edge of the eye

- The user: "the leg is 12mm long, 4mm at the widest place. the legs need to be printed lying down, so they attach
  to a side of the eve and the eye is standing up", "the eyes should be round and not flat but flat on the side of
  their peck". The layers then run along the peg, so it does not snap between layers.
- The peg's underside is cut flat (3.35 mm high, 4 mm wide) so the shank lies on the bed between the rings.
- Each shape is turned to stand well: lids down, lashes up, cross on two feet (a rib joins its middle to the peg).
- Domes are a Poisson "blow-up" of the outline (half a ball for a circle), so one method fits every shape.

## 2026-12-26: eye shapes: a table of mirrored pairs, 5 to 10 mm

- The user: "Pair them and make them an SVG for eye shapes. Each of these eye shapes should also be mirrored",
  "a table - it varies in size from 5mm to 1cm". So: rows are shapes, columns are sizes in 1 mm steps.
- The sketch was scanned sideways; turned 90 deg clockwise (assumed: then the closed eye lies flat and the
  lashes point up). The faint half moon in the sketch is left out as a draft of the filled one.
- Redrawn as clean outlines instead of traced: a trace keeps the pencil's gaps and loose strokes.
- The eye as drawn is the right one of the pair, so the lashes point outwards.

## 2026-12-21: test prints only in the app

- The user: "only the ivy log and the rose model should be in the models directory - the others are now in the app".
  The six test-print folders (temperature and retraction tower, overhang, wall, size, fit test) were removed from
  `models/`; the Filament Calibration Wizard makes these prints now.
- Every version stays reachable as its git tag (the rule "never overwrite an older version"); calibration/README.md
  lists the last tag of each and how to check one out. Their built STL/G-code (not in git) were moved to
  `~/3D-test-prints-archive/` instead of being deleted.
- Kept: `calibration/` (printers, filaments, measured results, `make new/report/check`) and the shared tools
  (calibration.mk, test-tower.py, calib_parts.py, gcode-temps/retract/keepout), which the tagged versions use.
  Old decision entries that name the folders stay as written (history).

## 2026-12-20: rose lamp shade for a hanging lamp

- The user: "This is supposed to be for a hanging lamp", "so it needs to be closed at the bottom. I said the
  rose prints upside down", "so that it stands on the petal tips". Earlier versions were a standing lamp with
  the lampholder mount at the bottom of the bloom (a misunderstanding); not tagged, so the hanging rose is v1.
- Attachment as the user described it: a separate ring with the UK B22 hole on the lampholder, arms with holes
  for strings, holes for the strings in the shade; the shade hangs apart from the holder, so the bulb goes in
  through the 9 cm opening. Ring arms end above the string holes (radius from export/*-strings.json) so the
  strings hang straight; 3 strings, 3 mm teardrop holes 7 mm below the petal tips.
- String holes in the middle of a petal tip (smoothest rim within +-25° of evenly spaced directions): next to
  a petal edge the wall stands out sideways and the slicer dropped a thin piece of it.
- Steep flanks sideways (more than 0.8 mm out per mm around) get two lines: one line came out 0.4 mm there
  (the wall is offset square to a smoothed outline) and Cura left a 4 mm slit (lint: line with nothing below).
  Filament +7.7 % (limit 5-10 %).
- The inside of the closed point is its own cone (at most 50°, closed 1 mm below the point): a solid tip with a
  flat ceiling made Cura add a support column.
- cool_min_temperature 210 (was 200 in one place): Cura lowered the nozzle on the short last layers, which the
  lint rejects.

## 2026-12-20: rose lamp shade, bottom made of petals (superseded by the hanging rose)

- The user: "the bottom is closed. it is made of petals". The petals now start at the lampholder ring
  (petal-start 12 mm = the two-line mount, each next one 1 mm higher instead of 20 mm + 2.5 mm), rise out of
  it within 3.5 % of their length, and are wider at their base (claw 55 %), so they overlap like scales down to
  the ring. No sepals (they covered the bottom). The smooth layer under the petals is only 3 steps deep: 13 steps
  deep it put the wall just above the ring into shadow (light check 98 %, dark at 14-19 mm).
- Result: steepest overhang 57.2° (limit 58°), light reaches 100 %, 6.5 % of the wall two lines.

## 2026-12-20: rose lamp shade
- **Petals in a golden-angle spiral, all the same shape** (user: "the petals can be uniform and look the same").
  Flowers start their organs one after the other at about 137.5°; each petal is a bit further inside and
  starts a bit higher, which gives a rose's overlap. Sources found online only cover phyllotaxis in
  general (rose petals: no reliable data), so the golden angle is the usual model, not a measured rose.
- **Upside down, all petals reach the rim on the bed** (user). The mount is a cone at the top of the print.
- **58° overhang limit** although 70° printed fine (user hopes another filament works too): margin.
  Cura's support check uses a 60° support angle for this model (`SUPPORT_ANGLE` in its Makefile).
- **Wall offset sideways in each layer**, not along the surface normal: on steep surfaces a normal offset
  of 0.5 mm becomes a thinner line in the slicer. Petal edges are rounded over 0.8 mm: sharp steps made
  Cura draw thin tongues that the G-code lint found hanging in the air.
- **Light**: the bulb's glowing part is a 4 cm sphere (user). Every point of the inside wall must see some
  point of it directly; generate.py stops otherwise. Room for an 80 mm bulb stays (first request).
- **Filament: dual-colour black/red silk PLA** (user's AliExpress link); 210 °C until it is calibrated.

## 2026-12-20: 3D scanning with COLMAP + OpenMVS on the CPU
For the scooter phone holder the user wants to scan parts from a phone video. The work qube has no
graphics card (Qubes; the Intel Iris Xe stays with dom0), so CUDA tools (Meshroom depth maps, COLMAP
dense, RealityScan) are out. COLMAP (Debian package, CPU) gives the camera poses and OpenMVS 2.4.0
(built from source, CPU) the dense cloud and mesh. OpenMVS needs a one-line patch for Debian's OpenCV
4.10 (setup/patches/). Cloud apps (KIRI Engine, Polycam) stay an option when a scan must be fast.
Clamp sizes still come from caliper measurements: a phone scan is off by 1-2 mm.

## 2026-12-19

- **Lamp v4: leaf stalks of one thickness** (user: "the connection from leaf to stem must be of same thickness until it reaches the leaf"). The leaf outline from the Sketchfab model is now cut where the blade starts; the stalk drawn from the vine is lengthened by the stub's length, so blades keep their size and the stalk has one width all the way.
- **Wizard website with Hugo, like child-time-keeper**: same structure (prepare_site.py + Hugo 0.172.2 + flatpakref/flatpakrepo output formats), so both projects can later share one Flatpak repository and one way of publishing. The printers page reads the app's own printer profiles, so the site can never list a printer the app does not have.
- **Ten Marlin printers listed as "supported, not tested"**: they use their makers' usual start/end G-code and limits; tested printers come first and "tested" is only set after real prints.
- **Measuring pictures follow the model**: render.py measures the test print instead of assuming sizes, so shrinking a test does not break the pictures again.

- **Wizard: desktop first** (user): the Flatpak is the product; the Docker/web version stays but gets no new
  work. USB printing only in the desktop app.
- **Wizard: smaller test prints** (user: printing time is the real cost): overhang, bridge, shrinkage and
  tolerance models smaller and lighter; per-layer tests (temperature, retraction, fan, flow) cannot share a
  plate, fixed-setting tests measured the same way can (planned: size-and-fit plate, overhang-and-bridge plate).
- **gcode-audit on PyPI, the wizard only as Flatpak** (user); gcode-audit uses the user's usual tests.yml flow.

- **Filament calibration as its own web app** (user: "have this as a website that makes it really easy to perform each step", "Use the existing filament calibrator package as a base"): `~/filament-calibration-wizard` on top of filament-calibrator (PyPI, GPL-3.0); the guide's text is CC BY-NC-SA, so only its order and ideas are used. Docker image on Debian, not Alpine (cadquery-ocp has no musl builds). Details in its docs/decisions.md.
- **gcode-audit stays a separate package** after comparing printlint and orca_gcode_validator (none replays temperatures, Z into the print or filament over nothing): `~/gcode-audit`, own repo.
- **Lamp v3: closed bottom edge** (user: "remove the holes at the bottom"): `--notches 0`; the plate is no longer dented. Lamp v3 also prints with 8 mm retraction at 40 mm/s (filament calibration) and lints with `--max-retract 8`. On the SD card for a test print; still a draft (renders not committed) until approved.
- **Retraction at most 8 mm** (geeetech-wood-walnut on the Vyper): retraction tower v2 (8 to 14 mm at 40 mm/s) left holes in the wall from 9 mm on; 8 mm strung least. The filament yaml now uses 8 mm at 40 mm/s and records `max_retraction_mm: 8`; the lamp lints with `--max-retract 8`.
- **Calibration set for every printer and filament.** The user asked for minimal towers and tests for overhang angle, wall thickness per line count, sizes in X/Y/Z and a slide-in fit, runnable per printer and filament with YAML results. Shared Cura profile per printer (`calibration/printers/`, copied from the lamp's, identical) + filament settings (`calibration/filaments/*.yaml`) + per-test overrides in one shared `tools/calibration.mk`; filament id `geeetech-wood-walnut` (the spool id stays `geeetech-wood-black-walnut-1`). The towers' own `print/anycubic-vyper.json` files are gone from the new versions (still in their tags).
- **Minimal towers** (retraction v3, temperature v2): 20 mm single-line tube + one 6 mm solid pin 12 mm behind it, 6 mm levels; overhang bumps and back stripes removed (the overhang test covers them). Retraction tower 39 min instead of 1 h 36 min.
- **Size test as a stepped block** (20/15/10/5 mm steps, 5 mm each, flush in a corner) instead of four cubes: same 12 measurements, about 1.5 g. **Wall test as L shapes** so each wall gives an X and a Y value and stands up alone; model thickness = what Cura lays (0.5, 1.0, 1.4, 1.8 mm with 0.5 outer / 0.4 inner lines). **Overhang test flat**: fins with a fixed 10 mm slope length, rows for 1 and 4 lines.
- **Fit test: taper 1:20 per side, scale on the wedge.** 0.1 mm of fit = 1 mm of travel. The scale was first engraved on the block next to the slot, but every engraving there (a closed "0" leaves an island; ticks leave thin strips or notches the comb boundary can't use) made Cura travel straight across the slot on the top layers; with the scale on the wedge (read at the block's front edge) the block has no islands and `tools/gcode-keepout.py` finds no travel over the slot. Reading = model gap at which the parts touch.
- **cool_min_temperature 195 in the filament settings.** The lint flagged `M104 S199.4` on the short layers of the small tests: Cura heats layers below the minimum layer time toward `cool_min_temperature`, which the captured profile had at 200 C. Set to the print temperature.
- **`.DELETE_ON_ERROR` in calibration.mk**: a G-code that fails the lint or the keep-out check is deleted, so `make` can't later treat it as up to date.

- **Parameters in file names.** The user asked that test towers and other parametrized prints carry their range or parameters in the file name, so the SD card shows what a file tests: `<model>-v<N>-<parameters>-<printer>.gcode` (e.g. `retraction-tower-v2-8-14mm-40mms-…`, `temperature-tower-v1-220-190C-…`). The Makefiles build the names from VALUES/TEMPS/SPEED; the STL carries the range (the digits are in the model), the G-code also the speed. Only the current versions were renamed (retraction v2, temperature v1); retraction v1 and the print log keep the names they were printed under.

- **Retraction tower v2: 8 to 14 mm.** The user's v1 print (2 to 8 mm at 40 mm/s) still left residue at 8 mm; they asked for 8 to 14 (8 repeated to compare). The lint's 10 mm retraction limit is raised only for this model (`--max-retract $(LAST)`, the tower's top value); every other print keeps 10 mm. Risk noted in the README: long retractions on the Vyper's Bowden setup can clog the hot end. Firmware E limit is 80 mm/s (Marlin example config for the Vyper), so speed is the next variable if length doesn't fix it.

## 2026-12-18

- **G-code lint checks the print itself, not only the machine** (the user: "This is more about the prints that
  are generated"): first layer on the bed, layers strictly rising without gaps or repeats, typical line width
  (catches a wrong filament diameter or flow), filament over nothing (floating pieces; walls over air = error,
  so a shifted layer is caught; bridges/solid surfaces over a hollow = warning up to 25 mm from the anchor),
  header vs. real extrusion and layer count (a post-processing script or a cut-off file), and with
  `--settings` the agreed slicer settings (layer heights, temperatures, retraction, line width, filament
  diameter). Model Makefiles keep the slicer overrides in `SET` so slicing and lint use the same values.
- **Mutation tests instead of random G-code** (the user asked whether random codes would help): random files are
  rejected at once and show little; instead `make test` injects 22 realistic mistakes into a good print and
  requires each to be caught, and fuzzes 150 damaged files only to prove the lint never crashes. The first run
  found 4 mistakes the lint missed and a crash; all fixed.
- **Moves outside the bed after the print are a warning, not an error** (the user: "the printer fixes this issue
  through hardware switches"). Cura's Vyper end code (`G91` … `G1 Y180`) is upstream issue
  https://github.com/Ultimaker/Cura/issues/16621 (closed 2026-09 without a fix; the 4MAX, i3 Mega, i3 Mega S and
  Vyper definitions have it). No upstream patch for now; our own settings keep the `G90` fix.

- **G-code lint** (`tools/gcode-lint.py`, `make gcode-lint`, self-test `make test`): found no existing tool that
  replays Marlin G-code against a printer model (pyGCodeDecode simulates, bambu-rs has a cold-extrusion guard;
  neither checks bounds, collisions, temperatures and printer-changing commands together), so wrote our own.
  It runs after every slice and before `make sd` copies anything. Temperature model: slow heating (1.5 °C/s)
  and fast cooling (3 °C/s), so "is the nozzle hot enough" is judged strictly.
- **Fixed Cura's Vyper end G-code**: it switched to relative moves (G91) and then sent `G1 Y180`, i.e. 180 mm
  further than the bed can go (the firmware's software endstops stopped it, so prints were fine). Now `G90`
  comes before `G1 Y180` in every model's `print/anycubic-vyper.json`. The already printed lamp v1/v2 G-codes
  keep the old end code (released files are not changed); the retraction tower on the SD card too, until it is
  copied again.
- **Retraction tower** (models/retraction-tower): same shape as the temperature tower, geometry moved to the
  shared `tools/test-tower.py` (the temperature tower's own generate.py stays as it was for its v1).
  All at 195 °C; retraction 2–8 mm per level at 40 mm/s (the lamp had 6.5 mm at 25 mm/s, a slow retract
  strings more). Lengths are rewritten in the G-code (`tools/gcode-retract.py`, absolute E: only the retract
  line changes, the prime goes back to the same E), because Cura can't change retraction by height.
- **Overhangs clean only at 195 °C** (user, from the tower photos): another reason for 195 °C.
- **Strings are a retraction problem, not temperature or moisture**: the tower strings between the pins
  and the tube at every level from 220 down to 190 °C, and the user says the filament is dry. Digits are
  clean only at 190–195 °C, confirming 195 °C. Next: a retraction test (distance/speed) before tuning the lamp.
- **Lamp prints at 195 °C (first layer 200 °C)**: the temperature tower showed the most solid layers at 195 °C
  (user's judgement). The first layer stays at 200 °C for bed adhesion of the plate. Set in the lamp's
  `print/anycubic-vyper.json`; v3 G-code re-sliced with it. Cooler also tends to string less.
- **Plant rule: leaves are attached.** Each leaf's petiole is drawn from its stem node until it
  reaches the leaf blade (it was stopping short for 14 of 39 leaves in the v3 draft), and
  treelib.unattached_parts checks every leaf connects through stalks and stems to the ground;
  the build stops otherwise. Applies to all plant generators.
- **Ivy winds up around the log again** (user liked v1/v2): stems prefer a lean of 0.7 rad
  (`--spiral`, 0 = straight up) while still following the bark fissures.
- **No windows opened unasked**: windows Claude opened caught the user's typing focus; xdotool
  can't minimize in a Qubes VM (no window manager there). Firefox loads tabs from other programs in
  the background (browser.tabs.loadDivertedInBackground in the profile's user.js).
- **Temperature tower** (models/temperature-tower): a single-line tube with the lamp's print settings
  instead of a classic solid tower, so it tests what the lamp needs (thin-wall bonding, blobs at
  two-line spots, strings on travels, 35°/45° lean). Generated with numpy (no Blender needed);
  digits are 7-segment shapes (no font license). Temperature steps are M104 without waiting
  (no blob); tools/gcode-temps.py inserts them.
- **v3 fissures**: keep the dark two-line fissures; the user accepts start/stop points on the inside.
- **F3D** (Flathub `io.github.f3d_app.f3d`, user install, launcher `f3d`) is the 3D viewer;
  `make view` opens the STL in it (user asked for a flatpak 3D viewer).
- **Photos of prints** go to `models/<m>/photos/v<N>-*.jpg` (≤800 px), shown in the model README
  ("Printed") and next to the render in the top-level gallery.
- **Blobs, strings and pinholes on the v2 print come from the variable wall thickness.** Test
  slices: a wall of one thickness gives 1 path per layer and ~0.1 retractions per layer; any
  thickness change (the two-line dark fissures) makes Cura's Arachne walls split each layer into
  7-18 paths with 5-15 retractions (start/stop blobs, travel strings, under-extrusion after each
  retraction). Wider single lines (wall count 1) don't help.

## 2026-12-17

- **Sketchfab description with pictures**: Markdown images from the version's git tag on GitHub
  (`raw.githubusercontent.com/.../<model>-v<N>/.../renders/*.jpg`), added by
  `tools/sketchfab-upload.py` from `print/sketchfab.json` ("images"). Sketchfab allows only
  1024 characters, so the text is short and 3 pictures fit (day, night, detail); the tool refuses
  longer descriptions. `make sketchfab-update` changes an uploaded model's text (PATCH).
- **Generative AI on Sketchfab**: the public API (v3 swagger) has no AI field, so every upload gets
  Sketchfab's `createdwithai` tag and a line "Made with Blender and generative AI (Claude)". If the
  Sketchfab editor has its own AI checkbox, the user ticks it by hand.
- **Commit and push automatically** after each finished change (user: "yes", asked whether to
  auto-push).
- **No prompt log**: `docs/prompts.md` and its hook were removed again (user: "prompts.md is not
  needed after a restart"). It stays in the git history of commit e2b1bcd (keys redacted).
- **Agent handover in the repo.** `docs/HANDOVER.md` (state and how to continue), this log and
  `docs/memory/` (copy of Claude Code's memory, `make memory`). Why: the user wants another agent
  to be able to pick up the work.
- **Claude commits automatically** on `main` after each finished change (user, 2026-12-17).
  The pre-commit hook now also refuses API keys (`tools/check-secrets.sh`), since logs are committed
  to a public repo.
- **Electricity estimate**: Vyper average 100 W while printing PLA (no measured value found;
  desktop FDM 50–150 W); price = UK Ofgem cap unit rate valid on the print date (26.32p/kWh
  Oct–Dec 2026, 32.69p/kWh Jan–Mar 2027). Replace with a plug-meter value and the real tariff.
- **Stopped prints are logged by layer share** (`PERCENT=`): the user says the printer's percent
  is per layer. (Stock Marlin counts file bytes; for the lamp the two differ by about 5 %.)
- **Filament log** in `filament/` (spools, prints, printers, electricity as CSV). Grams from the
  G-code length × filament cross-section × density (1.24 g/cm³ assumed for wood PLA). Spool
  Geeetech Black Walnut: 1 kg for 12 GBP. Lamp v1 and v2 logged as printed once.
- **GLB for viewing, STL and 3MF for printing.** Sketchfab gets the GLB in the filament colour
  (procedural shaders don't survive glTF); GitHub releases get STL, 3MF, GLB, G-code and settings.
  Sketchfab uploads are drafts (the user publishes), CC BY-SA, description links to the release.
  Only Sketchfab accepts uploads; Poly Pizza's API is download-only.
- **G-code at the top level of the SD card**: the Vyper cannot read files inside folders (tried).
  File names carry model, version and printer.
- **Lamp v2 approved**: 90 mm at the bed to 110 mm from 50 mm up, 225 mm tall, oak bark
  ("Jolcham Oak Bark 01", CC0), trunk shape along the grain (flutes, spiral twist, off-round, no
  up-and-down waves), two lines in the deepest 7 % of the fissures (+7.5 % filament, dark when lit),
  0.1 mm layers. The max circumference of 250 mm from v1 was dropped for the 110 mm width.
- **35° slope limit** (was 40°): with variable wall thickness Cura's auto-support still found
  overhangs at 40°; the support check (`make check`, auto-support ON must add nothing) is the
  acceptance test.
- **Variable wall thickness by own inner surface** (set back horizontally along the normal)
  instead of Blender's Solidify with a vertex group, which made Cura add a lot of support.
- **Shared tree code** in `tools/treelib.py` (trunk, bark, slope limit, wall thickness); every
  repeated step is a make target (user rule); long renders run in the background.
- **Versions**: outputs named `<model>-v<N>…`, annotated tag `<model>-v<N>`, README shows only the
  latest version, `VERSIONS.md` has the history; STL/G-code/blend are not in git but on the
  GitHub release of the version.
- **Pictures**: JPG, at most 800 px (`preview.jpg` 480 px for the gallery), so READMEs load fast.
- **Always work on main**, remote over ssh (user).
- **Print settings** live in `models/<m>/print/<printer>.json`; slicing runs CuraEngine from the
  Cura flatpak headless (`tools/cura-slice.py`); a settings .txt sits next to each G-code.
- **G-code names end with the printer** (`-anycubic-vyper.gcode`); only G-code goes on the card.
- **Lamp v1 design choices**: single 0.5 mm wall printed normally (not vase mode, because the
  broken top and notches split layers), skirt not brim (a brim runs into the notches), UK B22
  hole 29.5 mm, LED bulbs only (wood PLA softens at 55–60 °C).
- **Never Chrome**: images and pages open in Firefox, 3D files in Blender/Cura (user).
- **Speech recognition**: Speech Note (flatpak) was started but its download stalled and its
  runtimes are end-of-life; whisper.cpp + xdotool was proposed instead. Not decided by the user.

## 2026-12-16 / 17: setup

- **Rust Blender MCP** (rust-blender-mcp 0.5.7) replaces the Python blender-mcp; flatpak Blender
  needs `XDG_DATA_HOME` pointed at its sandbox data dir. Exec policy stays "guarded".
- **Reproducible setup**: `install.sh` + `setup/pins.sh` (commits, URLs, SHA-256), `SETUP.md`;
  `vendor/`, `apps/`, `.venv` are not in git.
- **Licensing**: REUSE 3.3, own work CC-BY-SA-4.0, code GPL-3.0-or-later, third-party only CC0 /
  CC-BY / CC-BY-SA (never NC or ND); one folder per model with `sources/` and `REUSE.toml`.
- **API keys** (Poly Pizza, Sketchfab) live in the git-ignored `.secrets.env` and the MCP config.
