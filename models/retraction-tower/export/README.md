# Exports of retraction-tower

`.gitkeep` marks this folder so it exists in git even when everything else in it is generated.

| File | What it is | In git? |
|---|---|---|
| `retraction-tower-v<N>.stl` | print model, in mm (`make model`) | no (rebuild it) |
| `levels.json` | height and retraction length of each level, read by `make gcode` | yes |
| `retraction-tower-v<N>-<printer>.gcode` | sliced print job with the retraction steps | no (re-slice it) |
| `retraction-tower-v<N>-<printer>.txt` | slicer and printer settings used for that G-code | yes |

- Only the `.gcode` goes onto the printer's SD card (top level); the settings `.txt` stays here.
- Licence: same as the model (see `../REUSE.toml` and the Credits in `../README.md`).
