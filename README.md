# 3D models

3D models designed with Blender and Claude, meant to be shared: every model has its own folder
under `models/` with pictures, a README, the sources it uses and its licenses
([REUSE](https://reuse.software/) compliant).

## Models

| | Printed | Model | |
|---|---|---|---|
| <img src="models/rose-lampshade/renders/preview.jpg" width="180"> | | [Rose lamp shade](models/rose-lampshade/) | Lamp shade for a UK B22 lampholder: a rose bud of 13 petals in a golden-angle spiral, 150 mm tall, printed upside down in black/red silk PLA with a one-line wall and no supports; the light reaches every petal tip |
| <img src="models/ivy-log-lampshade/renders/preview.jpg" width="180"> | <img src="models/ivy-log-lampshade/photos/v2-lit.jpg" width="110"> | [Ivy log lamp shade](models/ivy-log-lampshade/) | Lamp shade for a UK B22 lampholder: an oak log with climbing ivy, 110 mm wide, printed in wood PLA with a one-line wall and no supports; the deepest bark fissures show dark when lit |
| <img src="models/temperature-tower/renders/preview.jpg" width="180"> | | [Temperature tower](models/temperature-tower/) | Calibration: the best nozzle temperature for thin single-line walls (220 to 190 °C in 5 °C steps), with strings and blobs |
| <img src="models/retraction-tower/renders/preview.jpg" width="180"> | | [Retraction tower](models/retraction-tower/) | Calibration: the retraction length that strings least (8 to 14 mm) |
| <img src="models/overhang-test/renders/preview.jpg" width="180"> | | [Overhang test](models/overhang-test/) | Calibration: the steepest overhang without support, for one-line and four-line walls (30 to 70°), flat |
| <img src="models/wall-test/renders/preview.jpg" width="180"> | | [Wall test](models/wall-test/) | Calibration: how thick walls of 1, 2, 3 and 4 lines really print, in X and Y |
| <img src="models/size-test/renders/preview.jpg" width="180"> | | [Size test](models/size-test/) | Calibration: 5, 10, 15 and 20 mm in X, Y and Z, as one stepped block |
| <img src="models/fit-test/renders/preview.jpg" width="180"> | | [Fit test](models/fit-test/) | Calibration: the gap two printed parts need to slide together; a wedge in a tapered slot with a scale from −1 to +1 mm |

## Working here

- Calibrate a printer with a filament (six small test prints, results as YAML): [calibration/README.md](calibration/README.md)

- Set up the tools on a new machine: [SETUP.md](SETUP.md)
- Start a new model: `tools/new-model.sh <model-name>`; the rules are in [models/README.md](models/README.md)
- Build, check and print: `make help` and `make -C models/<model-name> help`
- Pictures for a model's README: `blender --background --python tools/preview.py -- models/<model-name>`

## License

Models, renders and docs: CC-BY-SA-4.0; code: GPL-3.0-or-later; third-party parts under their own
licenses, listed in each model's README and `REUSE.toml`. Check with `reuse lint`.
