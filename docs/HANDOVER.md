<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 Nicco Kunzmann -->

# Handover for the next agent

Read this, then [CLAUDE.md](../CLAUDE.md) (rules), [decisions.md](decisions.md) (why things are as
they are), [prompts.md](prompts.md) (what the user asked, in their words) and [memory/](memory/)
(Claude Code's memory, copied with `make memory`). Last updated 2026-12-17.

## Working rules (from the user)

- Commit automatically on `main` after each finished change (`make lint` passes; the pre-commit
  hook checks REUSE and refuses API keys). No feature branches. Remote: ssh
  `git@github.com:niccokunzmann/3d-models.git`.
- Log every decision that isn't obvious in `docs/decisions.md`; prompts are logged by a hook
  (`.claude/settings.json` → `tools/prompts-log.py`); refresh the memory copy with `make memory`.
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
- Filament: Geeetech Wood PLA "Black Walnut" 1.75 mm, 200 °C nozzle, 60 °C bed.
- Keys: `.secrets.env` (git-ignored): Poly Pizza and Sketchfab; also in the MCP server config.

## State

- **Ivy log lamp shade** (`models/ivy-log-lampshade`): v1 and v2 printed, tagged and released
  on GitHub (STL, 3MF, GLB, G-code, settings). v2 is the current version.
  - Sketchfab: v2 uploaded as a **draft** (`print/sketchfab-v2.json`); the user still has to set a
    thumbnail and lighting and publish it.
  - Cura's GUI profile "Ivy lampshade" still has v1 settings (0.2 mm, 1 wall); `make gcode` uses
    `print/anycubic-vyper.json` (0.1 mm, 2 walls) instead.
- **Filament log**: 88 g used of the Black Walnut roll (912 g left); costs £1.06 filament +
  £0.44 electricity (estimated).

## Open items

- Measure the Vyper's power with a plug meter and put it in `filament/printers.csv`; the user may
  give their electricity tariff (`filament/electricity.csv`).
- Speech input: Speech Note download stalled (EOL runtimes); whisper.cpp + xdotool with the
  phrase "do it" to send was proposed, not done.
- An STL viewer (f3d) was offered, not installed.
- Whether Claude should also push automatically after committing (asked 2026-12-17).

## Gotchas learned

- Cura auto-support finds overhangs that a 40° slope limit misses once the wall thickness varies;
  35° plus the `make check` test (auto-support ON must generate nothing) is the reliable check.
- The Vyper can't read G-code in folders. Its percent display runs behind the filament use.
- CuraEngine headless: `flatpak run --command=sh com.ultimaker.cura` with
  `/lib64/ld-linux-x86-64.so.2 --library-path /app/cura ./CuraEngine` (see `tools/cura-slice.py`).
- `tools/cura-settings-from-log.py` captures the settings of the last slice in the Cura GUI.
- Counting filament from G-code: count only extrusion beyond the previous maximum (un-retracts
  are not new filament), otherwise the total is ten times too high.
