# Exports of temperature-tower

`.gitkeep` marks this folder so it exists in git even when everything else in it is generated.

| File | What it is | In git? |
|---|---|---|
| `temperature-tower-v<N>.stl` | print model, in mm (`make model`) | no (rebuild it) |
| `levels.json` | height and temperature of each level, read by `make gcode` | yes |
| `temperature-tower-v<N>-<printer>.gcode` | sliced print job with the temperature steps | no (re-slice it) |
| `temperature-tower-v<N>-<printer>.txt` | slicer and printer settings used for that G-code | yes |

- Only the `.gcode` goes onto the printer's SD card (top level); the settings `.txt` stays here.
- Licence: same as the model (see `../REUSE.toml` and the Credits in `../README.md`).
