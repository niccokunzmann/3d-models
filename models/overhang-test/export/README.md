# Exports of overhang-test

| File | What it is | In git? |
|---|---|---|
| `overhang-test-v<N>.stl` | print model, in mm | no (`make model`) |
| `report.json` | the model's sizes (read by `tools/calibration.py new`) | yes |
| `overhang-test-v<N>-<filament>-<printer>.gcode` | sliced print job for one printer and filament | no (`make gcode`) |
| `overhang-test-v<N>-<filament>-<printer>.txt` | slicer and printer settings used for that G-code | yes |

- Only the `.gcode` goes onto the printer's SD card; the settings `.txt` stays here.
- Licence: same as the model (see `../REUSE.toml` and the Credits in `../README.md`).
