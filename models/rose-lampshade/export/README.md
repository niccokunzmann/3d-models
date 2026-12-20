# Exports of rose-lampshade

Files made from the model for use elsewhere. `.gitkeep` marks this folder so it
exists in git even when everything else in it is generated.

| File | What it is | In git? |
|---|---|---|
| `rose-lampshade.glb` / `.fbx` | 3D export for games, web, other apps | yes, if small |
| `rose-lampshade.stl` | print model, in mm | no (rebuild it) |
| `rose-lampshade-<printer>.gcode` | sliced print job; the printer model goes at the end of the name | no (re-slice it) |
| `rose-lampshade-<printer>.txt` | slicer and printer settings used for that G-code | yes |

- Only the `.gcode` goes onto the printer's SD card; the settings `.txt` stays here.
- Licence: same as the model (see `../REUSE.toml` and the Credits in `../README.md`).
