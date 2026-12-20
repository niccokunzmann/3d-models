<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 Nicco Kunzmann -->

# Handover for the next agent

Read this, then [CLAUDE.md](../CLAUDE.md) (rules), [TODO.md](TODO.md) (tasks in progress),
[experiments.md](experiments.md) (what test runs showed, with timings), [decisions.md](decisions.md)
(why things are as they are) and [memory/](memory/) (Claude Code's memory, copied with `make memory`).
Last updated 2026-12-20.

## Working rules (from the user)

- Commit and push automatically on `main` after each finished change (`make handover lint`; the
  pre-commit hook checks REUSE and refuses API keys). No feature branches. Remote: ssh
  `git@github.com:niccokunzmann/3d-models.git`.
- Log every decision that isn't obvious in `docs/decisions.md`; refresh the memory copy with
  `make memory` (part of `make handover`).
- Repeated tasks are make targets (`make help`, `make -C models/<m> help`); long builds and
  renders run in the background.
- Open images and pages with `firefox`, never `xdg-open` (Chrome is the default) or Chrome.
- REUSE-compliant, publishable repo; never NC/ND assets.
- Models are versioned; never overwrite an old version. G-code names end with the printer; only
  G-code goes on the SD card, at its top level.
- Log every print: `make -C models/<m> printed` (`PERCENT=` for a stopped print), report with
  `make filament`.

## Machine

- Qubes OS AppVM (Debian). Packages installed with apt are lost on reboot (xdotool, clang and
  ArmorPaint's build libraries); install them in the template VM to keep them. `/tmp` is a 1 GB
  tmpfs: delete big scratch files.
- Blender 5.3 and UltiMaker Cura 5.14 are user flatpaks; launchers in `~/.local/bin`
  (`blender`, `cura`). Flatpak Blender runs in `/app/blender`: pass absolute paths to scripts.
- Blender MCP: rust-blender-mcp 0.5.7 (user-scope MCP server `blender`, guarded exec); check with
  `XDG_DATA_HOME=~/.var/app/org.blender.Blender/data rust-blender-mcp doctor`. The old Python
  "MCP for Blender" add-on is still enabled in Blender (port 9876) though nothing uses it.
- Printer: Anycubic Vyper (0.4 mm nozzle, 245 × 245 × 260 mm). SD card "VYPER-3D" is attached to
  the qube as a block device and automounts at `/mnt/vyper-sd`
  (`/rw/config/rc.local.d/vyper-sd.rc`); sync and unmount before the user detaches it.
- Filament: Geeetech Wood PLA "Black Walnut" 1.75 mm, 195 °C nozzle (first layer 200 °C; from the temperature tower), 60 °C bed.
- Keys: `.secrets.env` (git-ignored): Poly Pizza and Sketchfab; also in the MCP server config.

## State

- **Ivy log lamp shade** (`models/ivy-log-lampshade`): v1 and v2 printed; v1 to v4 tagged and released
  on GitHub (STL, 3MF, GLB, G-code, settings). v4 is the current version (leaf stalks of one
  thickness to the leaf); v3 and v4 have Sketchfab drafts (print/sketchfab-v3.json, -v4.json) the user
  has not published yet. v4's G-code is not on the SD card yet (`make sd` when the card is attached).
  - Sketchfab: v2 uploaded (`print/sketchfab-v2.json`) and published by the user; description with
    3 pictures from GitHub and the `createdwithai` tag (`make sketchfab-update` after text changes).
    Sketchfab's own AI checkbox (if any) can't be set by the API: the user sets it in the editor.
  - Cura's GUI profile "Ivy lampshade" still has v1 settings (0.2 mm, 1 wall); `make gcode` uses
    `print/anycubic-vyper.json` (0.1 mm, 2 walls, 195 °C) instead.
  - v2 print showed blobs/strings where the two-line fissures start and stop (about 8-10 paths per
    layer). Ideas not done yet: retraction/wipe/seam tuning, fan about 70 %, "pleats".
- **Temperature tower** (`models/temperature-tower`): v1 printed; best layer strength at 195 °C,
  now the lamp's temperature (first layer 200 °C). Photos in its README: digits clean only at
  190–195 °C; strings at every level although the filament is dry, so retraction needs a test next
  (current: 6.5 mm at 25 mm/s, travel 120 mm/s, combing all, no coasting, no z-hop). Overhangs clean only at 195 °C.
- **G-code lint**: `make gcode-lint` (each model's current G-code, checked against the model's
  `print/<printer>.json` + the Makefile's `SET` overrides), `make test` (16 hand-written cases, 22 mutations of a
  realistic print, 150 fuzzed files). Runs automatically after slicing and in `make sd`. Warnings that are
  expected: the fat purge line and `G5` in Cura's Vyper start code, and "bridge": the lamp's bottom ring and the
  towers' bases are hollow (0 % infill), so their solid top is a bridge over the hollow (13.5 / 18.5 mm from
  where it is held). Moves outside the bed after the print are only a warning (the user: the printer's end
  switches handle it; known upstream as Cura issue #16621, closed without a fix).
- **Calibration** (`calibration/`, 2026-12-19): six test prints per printer + filament (temperature tower v2, retraction
  tower v3, overhang, wall, size, fit test), all sliced for anycubic-vyper + geeetech-wood-walnut and lint-clean; results file
  `calibration/results/anycubic-vyper/geeetech-wood-walnut.yaml` is empty, waiting for prints and measurements. Not on the SD card
  yet (`make -C calibration sd`). The card still has retraction tower v2 (8–14 mm, big tube) under the old name
  `retraction-tower-v2-anycubic-vyper.gcode`. Retraction v1 (2–8 mm) printed: residue still at 8 mm. When results come in:
  `make -C calibration report`, put temperature/retraction into `calibration/filaments/geeetech-wood-walnut.yaml` and the lamp's print json, re-slice lamp v3.
- **Filament log**: 96 g used of the Black Walnut roll (904 g left); `make filament` for costs.

## Open items
- **Filament calibration wizard** (~/filament-calibration-wizard, GitHub niccokunzmann/filament-calibration-wizard,
- **Wizard website** (2026-12-19): Hugo site in `~/filament-calibration-wizard/website/` (front page for beginners, Download, Printers from `src/fcwizard/printers/*.yaml`, Changes, About); deployed by the release workflow (tag `v*`) to filament-calibration-wizard.quelltext.eu (Pages custom domain set; DNS A/AAAA records point to GitHub). v0.1.0 is tagged, released (signed flatpak on GitHub) and the website is live with HTTPS enforced. sloppack.github.io lists the app; its checker (`python3 check.py niccokunzmann/filament-calibration-wizard` from https://sloppack.github.io/check.py) reports "available"; the live catalogue lists it as available since 2026-12-19 20:29 (refresh started by hand with `gh workflow run catalogue.yml -R sloppack/sloppack.github.io`: the scheduled refresh often does not run). Both apps (also Child Time Keeper) show the "Download on sloppack" badge in README and download page (needs sloppack commit 3560fad pushed for the badge image). The website is built with https URLs from hugo.toml (Pages reported http before "Enforce HTTPS"). Re-running the pages job inside an old run needs its old `github-pages` artifact deleted first. Since v0.1.0: combined plates ("Size and fit", "Overhangs and bridges") and the press-fit test, not released yet. The desktop app has an MCP server (`fcw-mcp`, off by default), job cancel, a dialout guide, an About page with licenses, and 10 untested Marlin printers. Test prints for the main steps take 4 h 20 min / 32 g on the Vyper. The project page lists the steps as a table (aligned columns, no green tags). Printers (`data/my-printers/`), filaments (`data/filaments/`) and calibrations (`data/projects/`) are separate (661facc): E-steps per printer, diameter per filament, the rest per pair. Badges on the download pages go live only with the next release tag of each app (the sites deploy on `v*` tags).
- **sloppack catalogue** (~/sloppack.github.io, the user's to-do list in todo.txt, git-ignored): code moved to `sloppack/`, tests to `tests/` (run `python3 -B -m sloppack.sync`, `hugo --minify`, `pytest --site-dir=public` with `=`); two-step install on app pages, agent links in the footer, every page also as `index.md`, SEO, badges `static/badge*.svg`. Discovery topic is now `sloppack` (commit 0992920; all ten repos have only the topic `sloppack`). The eight demo repos show the badge in README and page footer. All sloppack commits are pushed and live (last a19f219): app pages like Flathub (small install button with the commands in its menu, screenshots, then the description; JSON link only in the footer), no badge on sloppack's own pages, installable demos keep their browser link, and the publisher action (pinned fbdc8e3) gives an empty Pages site an index.html that redirects to the app's sloppack page. The eight demos build a Flatpak (GTK + WebKit window around the built page, packaging/ in each repo) in their Pages workflow; the user set the secret FLATPAK_GPG_PRIVATE_KEY in each demo repo (2026-12-20, same key C04CB052…FD2E as CTK and the wizard), all eight are published signed (`<site>/flatpak/<app-id>.flatpakref`), check.py says available, and the catalogue shows them with Install button plus browser link. Wizard v0.2.0 and CTK v0.1.34 released (download pages with the badge: wizard /download/, CTK /install/).
  public, pushed 2026-12-19). Desktop app (Flatpak) only: Docker was removed on 2026-12-19 at the user's request.
  Done: step guides (3D preview, rendered measuring pictures with numbered places, `make guides`), "what this
  finds" per step, estimated time/grams per test (`make estimates`), printer on USB (only audited prints and
  checked actions, no console; FCW_FAKE_PRINTER=only for tests), smaller overhang/bridge/shrinkage/tolerance
  tests (19.5 h -> about 11 h for all). After each feature: `make flatpak` in the background.
  Open: temperature tower still 4 h (own small tower); combine shrinkage + holes/pegs + press-fit wedge into a
  "size and fit" plate and overhangs + bridges into one plate; MCP server option (fixed tools only, no shell,
  no paths, no printer commands); About page with a Licenses tab (REUSE + pip-licenses); user access to
  /dev/ttyUSB0 (group dialout; Qubes: persist via /rw/config); tag v0.1.0 after Pages is on and the secret
  FLATPAK_GPG_PRIVATE_KEY is set.
- **The Vyper is on USB (/dev/ttyUSB0, CH340)**: never open the port unasked, it resets the printer mid-print.
- **gcode-audit** (~/gcode-audit, GitHub niccokunzmann/gcode-audit, public): CI tests.yml (lint, tests on
  3.9 and 3.14, wheel; tag v* -> PyPI trusted publishing, environment pypi -> GitHub release). The user needs
  a PyPI pending publisher (project gcode-audit, workflow tests.yml, environment pypi) before tagging v0.1.0.
  This repo still uses its own tools/gcode-lint.py; switch to the package once it is on PyPI.

- Asked the user: should the lamp's bottom ring be printed solid or with some infill instead of hollow
  (lint "bridge" warning)? It adds filament (a solid ring roughly +10 %).

- Measure the Vyper's power with a plug meter and put it in `filament/printers.csv`; the user may
  give their electricity tariff (`filament/electricity.csv`).
- Speech input: Speech Note download stalled (EOL runtimes); whisper.cpp + xdotool with the
  phrase "do it" to send was proposed, not done.

## Gotchas learned

- Cura auto-support finds overhangs that a 40° slope limit misses once the wall thickness varies;
  35° plus the `make check` test (auto-support ON must generate nothing) is the reliable check.
- The Vyper can't read G-code in folders. Its percent display runs behind the filament use.
- CuraEngine headless: `flatpak run --command=sh com.ultimaker.cura` with
  `/lib64/ld-linux-x86-64.so.2 --library-path /app/cura ./CuraEngine` (see `tools/cura-slice.py`).
- `tools/cura-settings-from-log.py` captures the settings of the last slice in the Cura GUI.
- Counting filament from G-code: count only extrusion beyond the previous maximum (un-retracts
  are not new filament), otherwise the total is ten times too high.
