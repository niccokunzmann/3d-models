# Calibration

Small test prints that measure what a printer does with a filament, and the results as YAML, so every
printer and every filament gets its own numbers.

## The tests

| Test | Measures | Time, filament (Vyper, wood PLA) |
|---|---|---|
| [Temperature tower](../models/temperature-tower/) | nozzle temperature: strength, blobs, strings (220 to 190 °C) | about 45 min, 1.1 m (about 3 g) of filament |
| [Retraction tower](../models/retraction-tower/) | retraction length against strings (8 to 14 mm at 40 mm/s) | about 39 min, 1.0 m (about 3 g) of filament |
| [Overhang test](../models/overhang-test/) | steepest overhang without support, for 1-line and 4-line walls (30 to 70°) | about 36 min, 0.8 m (about 2 g) of filament |
| [Wall test](../models/wall-test/) | real thickness of walls of 1, 2, 3, 4 lines, in X and Y | about 23 min, 0.7 m (about 2 g) of filament |
| [Size test](../models/size-test/) | 5, 10, 15, 20 mm in X, Y and Z: scale and offset | about 16 min, 0.5 m (about 2 g) of filament |
| [Fit test](../models/fit-test/) | the gap two parts need to slide together (wedge in a tapered slot, scale −1 to +1 mm) | about 29 min, 1.1 m (about 3 g) of filament |

All six: about 3 h 10 min and 5.2 m (about 15 g) of filament.

## Printers and filaments

- `printers/<printer>.json`: the printer's Cura settings (machine, speeds, layer height 0.1 mm, …).
- `filaments/<filament>.yaml`: what the filament is, its default spool (`filament/spools.csv`) and the slicer
  settings that suit it (`cura:`: temperatures, retraction, fan). Update them from the results.
- Each test adds its own settings (walls, infill) in its `Makefile`; see `tools/calibration.mk`.

## Use

```sh
cd calibration
make gcode PRINTER=anycubic-vyper FILAMENT=geeetech-wood-walnut   # slice all six (each checked by tools/gcode-lint.py)
make sd                                                           # copy their G-code to the SD card
make new                                                          # start results/<printer>/<filament>.yaml
# print, measure, fill in the YAML
make report                                                       # what it means, suggested settings
make -C ../models/<test> printed                                  # log the filament use
```

The G-code names say test, version, parameters, filament and printer, e.g.
`retraction-tower-v3-8-14mm-40mms-geeetech-wood-walnut-anycubic-vyper.gcode`.

## Results

`results/<printer>/<filament>.yaml` holds the measurements (null = not measured yet). `make report` reads them:

- **Temperature, retraction:** the best levels go into the filament's `cura:` settings.
- **Overhang:** the steepest clean angle; the lamp's slope limit and `support_angle` follow from it.
- **Walls:** measured minus model thickness, per line count.
- **Size:** a straight line through measured against model sizes, per axis: the slope is a scale error,
  the offset is how much every outside surface grows (Cura's `xy_offset` takes it back); in Z, a negative offset is a squashed first layer.
- **Fit:** the reading is the gap the model needs for two parts to touch; add about 0.2 mm for a sliding fit.
