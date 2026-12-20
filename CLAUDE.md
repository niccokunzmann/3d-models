# 3D workspace

Blender + Claude pipeline (see 3d.txt for the source list).
Setup is reproducible: `./install.sh` with pins in `setup/pins.sh`; docs in SETUP.md. When adding or updating a tool, update the pins and SETUP.md too.

## Tools
- **Blender 5.3** (flatpak): `flatpak run --user org.blender.Blender`
  - Headless script: `flatpak run --user org.blender.Blender --background --python-exit-code 1 --python script.py`
- **Blender MCP (Rust)** — `blender` MCP server, user scope: rust-blender-mcp 0.5.7
  (binary + bridge in ~/.var/app/org.blender.Blender/data/rust-blender-mcp/bin; env XDG_DATA_HOME points there
  because flatpak Blender writes its instance files under its sandboxed data dir).
  Blender extension "Blender MCP (Rust)" starts with Blender. Check the chain with:
  `XDG_DATA_HOME=~/.var/app/org.blender.Blender/data rust-blender-mcp doctor`
  Typed tools (scene, object, modifier, material, uv, bake, render, look, batch, exec...). Exec policy: guarded.
- Old Python Blender MCP (ahujasid) add-on may still be installed in Blender (port 9876); superseded, not set up by install.sh.
- **Python venv** `.venv/`: build123d (CAD-style modeling), pymeshlab (mesh cleanup/repair), xatlas (UV unwrap).
  Run with `.venv/bin/python`.
- **F3D** (flatpak 3D viewer): `f3d <file.stl|.3mf|.glb>`; use it to show models (`make view`).
- **glTF-Transform**: `export/node_modules/.bin/gltf-transform` (optimize/compress final .glb).

## Also installed (from 3d.txt)
- **Blender Agent Skills** (Claude Code plugin `blender-agent-skills`, 28 skills): start with `blender-core`.
  Its headless runner uses `blender` (wrapper in ~/.local/bin -> flatpak).
- **Blender add-ons** (enabled): Building Tools (`bpy.ops.btools.*`), RetopoFlow 3, Tripo 3D (needs a Tripo API key), MCP for Blender.
- **Tripo SDK**: `tripo3d` in .venv (needs TRIPO_API_KEY; paid API).
- **Apps** (commands in ~/.local/bin): `autoremesher`, `material-maker`, `armorpaint` (built from source in vendor/armorpaint/paint), `gltfpack` (meshoptimizer), `gltf-transform`.
- Source checkouts of every repo are in `vendor/`; downloaded release files in `apps/dl/`.

## Automation: use make
Repeated tasks are Makefile targets; add a target instead of running steps by hand.
- Repo: `make help` (lint, new model, install, check-all).
- Model: `make -C models/<name> help`: `model` (STL), `renders`, `check` (Cura auto-support ON must add none),
  `gcode` (+ settings .txt), `pictures`, `formats` (STL, 3MF, GLB), `release` (assets to the GitHub release), `sketchfab` (draft upload; `sketchfab-update` for its text: max 1024 characters, pictures from GitHub, `createdwithai` tag), `printed` (log a print's filament, time and electricity in filament/prints.csv, PERCENT= for stopped prints; `make filament` in the root shows use, costs and what is left per spool), `sd` (G-code only, to the top of /mnt/vyper-sd/: the Vyper does not read folders; the file name says model, version and printer), `view`.
  Slicer settings live in the model's `print/<printer>.json` (tools/cura-settings-from-log.py captures them from Cura).
- **Every G-code is checked** with `tools/gcode-lint.py` (printer model: homing, build volume, no Z going down into the
  print, temperature caps, no extrusion with a cold nozzle, no printer-changing commands; the print: first layer,
  rising layers without gaps, line width, filament over nothing, header vs. extrusion, cut-off files; and the agreed
  settings via `--settings print/<printer>.json` + the Makefile's `SET` overrides). `make gcode` and `make sd`
  run it; a model Makefile needs `SET`, `LINT` and a `gcode-lint` target. Self-test `make test` (hand cases,
  mutations of a realistic print, fuzzing): when you add a check, add a mutation that it must catch.
- Long steps (renders, model builds) run in the background.
- Shared geometry code (trunk, bark, slope limit, wall thickness) is in tools/treelib.py; test towers use tools/test-tower.py
  (+ tools/gcode-temps.py / gcode-retract.py to change a setting per level).
- **Calibration** (calibration/README.md): six test prints (temperature/retraction tower, overhang, wall, size, fit test) for
  each printer and filament: `calibration/printers/<printer>.json` + `calibration/filaments/<filament>.yaml` (+ the test's
  own settings) via the shared `tools/calibration.mk`; G-code `<test>-v<N>[-<params>]-<filament>-<printer>.gcode`.
  Results go into `calibration/results/<printer>/<filament>.yaml` (`make -C calibration new` / `report`). Flat test parts
  are built with build123d (tools/calib_parts.py). The fit test's G-code must pass tools/gcode-keepout.py (no travel over the slot).
- **Plants: every leaf hangs on a stalk joined to a stem**, back to where the plant starts. Generators check it
  with `treelib.unattached_parts` and stop if a leaf is loose.
- **Don't open windows unasked** (Firefox, F3D, Blender, Cura): in Qubes they catch the user's typing focus.
  Show pictures in the chat; open programs only when asked.

## Agents: handover, decisions, prompts, commits (MUST follow)
- Start with docs/HANDOVER.md (state, machine, open items). Keep it current when the state changes.
- Log every decision that isn't obvious from the code in docs/decisions.md (newest first, with the reason).
- Log every experiment (test runs, timings, what worked and what did not) in docs/experiments.md, and
  keep docs/TODO.md current with tasks in progress, so another session can pick them up.
- **Commit and push automatically** on main after each finished change: `make handover` (memory copy), `make lint`, commit, `git push`.
  The pre-commit hook refuses API keys (tools/check-secrets.sh) and REUSE errors.

## Conventions (MUST follow)
This folder is a git repo meant to be published, and it must stay **REUSE 3.3 compliant** (`tools/check-licenses.sh`, also a pre-commit hook).
- **Every model gets its own folder**: `tools/new-model.sh <model-name>` -> `models/<model-name>/`
  (.blend, sources/, export/, renders/, README.md with Credits, REUSE.toml). Save the .blend there; export .glb into its export/.
- Own work: CC-BY-SA-4.0 (models, textures, renders, docs); GPL-3.0-or-later (code).
- Third-party assets: only CC0 / CC-BY / CC-BY-SA (or other licenses that can be combined with CC-BY-SA-4.0). **Never NC or ND**: skip them in search results.
- For each imported asset: keep the original in sources/, add a REUSE.toml block (author, SPDX license, source URL),
  a credit line in the model README, and add its license to the combined expression of the .blend/export/renders.
  New license -> `reuse download <SPDX-ID>`. Run `reuse lint` before finishing.
- **Versions**: models are versioned and every version is kept: outputs named `<model>-v<N>…`;
  a print whose point is a parameter (test towers, a slicer override) has it in the name: `<model>-v<N>-<parameters>-<printer>.gcode`,
  e.g. `retraction-tower-v2-8-14mm-40mms-anycubic-vyper.gcode`, `temperature-tower-v1-220-190C-…` (the Makefile builds the name); a finished version is
  committed and tagged `<model>-v<N>`, the README shows only the latest version and links to VERSIONS.md (history). Never overwrite an older version.
- **Pictures**: small JPGs only (≤800 px, `renders/preview.jpg` ≈480 px for the gallery). Every model README shows images from its renders/ (renders, `tools/preview.py` views +
  overhang check, `tools/gcode-layers.py` for prints), and the model is listed with a picture in the top-level README.md.
- Full rules: models/README.md.
