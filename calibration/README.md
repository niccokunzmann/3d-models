# Calibration

Small test prints that measure what a printer does with a filament, and the results as YAML, so every
printer and every filament gets its own numbers.

## The tests

The test prints are now made by the [Filament Calibration Wizard](https://filament-calibration-wizard.quelltext.eu) app (its own repository:
[niccokunzmann/filament-calibration-wizard](https://github.com/niccokunzmann/filament-calibration-wizard)), which
slices, checks and prints them and keeps the results per printer and filament. The six test-print folders that were
in `models/` were removed on 2026-12-21; each version is kept in git as a tag:

| Test | Measured | Last version (git tag) |
|---|---|---|
| Temperature tower | nozzle temperature: strength, blobs, strings | `temperature-tower-v2` |
| Retraction tower | retraction length against strings | `retraction-tower-v3` |
| Overhang test | steepest overhang without support | `overhang-test-v1` |
| Wall test | real thickness of walls of 1 to 4 lines | `wall-test-v1` |
| Size test | scale and offset in X, Y and Z | `size-test-v1` |
| Fit test | the gap two parts need to slide together | `fit-test-v1` |

To print one again from here: `git worktree add ../3d-<tag> <tag>`, then `make -C ../3d-<tag>/models/<test> help`.
The shared tools they used stay in `tools/` (calibration.mk, test-tower.py, calib_parts.py, gcode-temps.py,
gcode-retract.py, gcode-keepout.py).

## Printers and filaments

- `printers/<printer>.json`: the printer's Cura settings (machine, speeds, layer height 0.1 mm, …).
- `filaments/<filament>.yaml`: what the filament is, its default spool (`filament/spools.csv`) and the slicer
  settings that suit it (`cura:`: temperatures, retraction, fan). Update them from the results.

## Use

```sh
cd calibration
make new      # start results/<printer>/<filament>.yaml
make report   # what the measurements mean, suggested settings
make check    # every results and filament file is valid YAML
```

## Results

`results/<printer>/<filament>.yaml` holds the measurements (null = not measured yet). `make report` reads them:

- **Temperature, retraction:** the best levels go into the filament's `cura:` settings.
- **Overhang:** the steepest clean angle; the lamp's slope limit and `support_angle` follow from it.
- **Walls:** measured minus model thickness, per line count.
- **Size:** a straight line through measured against model sizes, per axis: the slope is a scale error,
  the offset is how much every outside surface grows (Cura's `xy_offset` takes it back); in Z, a negative offset is a squashed first layer.
- **Fit:** the reading is the gap the model needs for two parts to touch; add about 0.2 mm for a sliding fit.
