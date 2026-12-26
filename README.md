# 3D models

3D models designed with Blender and Claude, meant to be shared: every model has its own folder
under `models/` with pictures, a README, the sources it uses and its licenses
([REUSE](https://reuse.software/) compliant).

## Models

| | Printed | Model | |
|---|---|---|---|
| <img src="models/eye-shapes/renders/preview.jpg" width="180"> | | [Eye shapes](models/eye-shapes/) | Ten eye shapes for facial expressions as an SVG table: mirrored pairs from 5 to 10 mm, ready to extrude or cut; six of them in 3D on pegs, as safety eyes for crochet toys |
| <img src="models/rose-lampshade/renders/preview.jpg" width="180"> | | [Rose lamp shade](models/rose-lampshade/) | Lamp shade for a UK B22 lampholder: a rose bud of 13 petals in a golden-angle spiral, 150 mm tall, printed upside down in black/red silk PLA with a one-line wall and no supports; the light reaches every petal tip |
| <img src="models/ivy-log-lampshade/renders/preview.jpg" width="180"> | <img src="models/ivy-log-lampshade/photos/v2-lit.jpg" width="110"> | [Ivy log lamp shade](models/ivy-log-lampshade/) | Lamp shade for a UK B22 lampholder: an oak log with climbing ivy, 110 mm wide, printed in wood PLA with a one-line wall and no supports; the deepest bark fissures show dark when lit |

## Working here

- Calibrate a printer with a filament: the test prints are now made by the [Filament Calibration Wizard](https://filament-calibration-wizard.quelltext.eu) app;
  the results measured here are in [calibration/](calibration/README.md). The old test-print folders are in git
  (tags `temperature-tower-v2`, `retraction-tower-v3`, `overhang-test-v1`, `wall-test-v1`, `size-test-v1`, `fit-test-v1`).

- Set up the tools on a new machine: [SETUP.md](SETUP.md)
- Start a new model: `tools/new-model.sh <model-name>`; the rules are in [models/README.md](models/README.md)
- Build, check and print: `make help` and `make -C models/<model-name> help`
- Pictures for a model's README: `blender --background --python tools/preview.py -- models/<model-name>`

## License

Models, renders and docs: CC-BY-SA-4.0; code: GPL-3.0-or-later; third-party parts under their own
licenses, listed in each model's README and `REUSE.toml`. Check with `reuse lint`.
