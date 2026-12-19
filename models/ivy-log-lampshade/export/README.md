# Exports of ivy-log-lampshade

Files are named with the model version (`-v1`, `-v2`, …): a new version adds new files and
keeps the old ones. `.gitkeep` marks this folder so it exists in git; the STL and G-code are generated and
not committed (see `/.gitignore`); every version's STL and G-code are attached to its
[GitHub release](https://github.com/niccokunzmann/3d-models/releases).

| File | What it is | In git? |
|---|---|---|
| `ivy-log-lampshade-v<N>.stl` | print model in mm, ~43 MB | no (release) |
| `ivy-log-lampshade-v<N>.3mf` | print model with units (mm), for slicers | no (release) |
| `ivy-log-lampshade-v<N>.glb` | for viewing (Sketchfab, web, AR), in the filament colour | no (release) |
| `ivy-log-lampshade-v<N>-anycubic-vyper.gcode` | print job for the Anycubic Vyper (0.4 mm nozzle) | no (release) |
| `ivy-log-lampshade-v<N>-anycubic-vyper.txt` | every slicer and printer setting used for that G-code | yes |

## Rebuild (from the model folder)

```sh
make model          # STL of the version in generate.py (VERSION)
make check gcode    # Cura support check, then G-code + settings .txt (settings: print/anycubic-vyper.json)
```

## Printing

- Only the `.gcode` goes onto the printer's SD card (`make sd`: to the top of the card, the Vyper does not read folders); the settings `.txt` stays here.
- v3 and v4: nozzle 195 °C (first layer 200 °C), retraction 8 mm at 40 mm/s, bed 60 °C, 0.1 mm layers, no supports, skirt (no brim), vase mode off: details in the `.txt`.

Licence: same as the model, `CC-BY-SA-4.0 AND CC0-1.0 AND CC-BY-4.0` (see `../REUSE.toml`).
