# Exports of ivy-log-lampshade

Files are named with the model version (`-v1`, `-v2`, …): a new version adds new files and
keeps the old ones. `.gitkeep` marks this folder so it exists in git; the STL and G-code are generated and
not committed (see `/.gitignore`). Rebuild them as described below.

| File | What it is | In git? |
|---|---|---|
| `ivy-log-lampshade-v1.stl` | print model in mm: one-line wall + 1.6 mm bottom plate, ~43 MB | no |
| `ivy-log-lampshade-v1-anycubic-vyper.gcode` | print job for the Anycubic Vyper (0.4 mm nozzle), ~11 MB | no |
| `ivy-log-lampshade-v1-anycubic-vyper.txt` | every slicer and printer setting used for that G-code | yes |

## Rebuild

```sh
# STL (and renders, .blend); the build checks overhangs, circumference and that the wall is one piece
blender --background --python "$PWD/../generate.py"
# G-code: open the STL in Cura with the profile "Ivy lampshade (wood PLA, 1 wall)"
cura ivy-log-lampshade-v1.stl
```

Save the G-code as `ivy-log-lampshade-v1-anycubic-vyper.gcode` (printer model at the end of the
name) and keep the `.txt` up to date when settings change.

## Printing

- Only the `.gcode` goes onto the printer's SD card; the settings `.txt` stays here.
- Nozzle 200 °C, bed 60 °C, no supports, skirt (no brim), vase mode off: details in the `.txt`.

Licence: same as the model, `CC-BY-SA-4.0 AND CC0-1.0 AND CC-BY-4.0` (see `../REUSE.toml`).
