<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 Nicco Kunzmann -->

# To do

Tasks in progress or waiting, across this repo and ~/filament-calibration-wizard (the wizard).
Agents keep this list current: add a task when it starts, tick it when it is done, delete ticked
tasks once they are in docs/HANDOVER.md or the git log. Newest first within each section.

## In progress

- [ ] Rose lamp shade v1 (models/rose-lampshade), now for a hanging lamp: closed bottom, three string holes,
      hanger ring (hanger.py); checked (G-code lint OK for both); waiting for the user's review. Then: calibrate the silk black/red
      filament (temperature tower) and set its temperature in print/anycubic-vyper.json; price of the spool
      in filament/spools.csv.
- [ ] Wizard bug: restart_app (MCP and the app's button) closed the old window but the new version did not
      start (2026-12-20 21:08, from build 81405ed2's predecessor). Started by hand with `make open`.
      Check the host spawn in desktop.py (flatpak-spawn --host flatpak run, sg dialout).
- [ ] Wizard: faster test prints (committed 56ef066): retraction tests as one D-tower with numbers
      and a pin, no infill where it does not matter, small bases. Background: flatpak build, then new
      time estimates and measuring pictures (`make estimates guides`), then commit them.
- [ ] Wizard: offer to check firmware retraction over USB (M503 shows M207) when connecting? (asked)
- [ ] Scooter handlebar scan (video 2026-12-20): the pipeline runs (8-9 min with fewer frames; about
      20-25 min with the default all-pairs matching), but the result is the brick wall behind the scooter:
      its black parts have no texture. Needs a new video with masking tape on the handlebar, or the
      caliper measurements alone.

- [ ] Teapot: real height in mm from the user, then `make scan-turned OUT=scans/teapot HEIGHT=…` and, if it
      should be kept, a model folder (tools/new-model.sh) with the scan as its source.

## Waiting

- [ ] Scooter phone holder: needs caliper measurements (handlebar diameter twice, free length,
      phone size with case, position) and the scan.

- [ ] Lamp v4 G-code onto the SD card when it is attached.
- [ ] gcode-audit on PyPI: the user adds the pending publisher (project gcode-audit, workflow
      tests.yml, environment pypi).
- [ ] Qubes: `usermod -aG dialout user` in /rw/config/rc.local (user), and the scan packages
      (SCAN_APT_PACKAGES) in the template VM so they survive a restart.
- [ ] Wizard: release v0.3.0 when the current features are tried (website and flatpak only change on a tag).

## Done today (2026-12-20)

- [x] Wizard: print exactly the model that is shown; slicer profiles (PrusaSlicer, Cura, OrcaSlicer);
      MCP: current_view, step_pictures, slicer_profile, print progress; one app at a time;
      temperature tower without solid infill.
- [x] 3D: `make scan` (ffmpeg, COLMAP, OpenMVS built from source, documented in SETUP.md).
