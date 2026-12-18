# 3D models

3D models designed with Blender and Claude, meant to be shared: every model has its own folder
under `models/` with pictures, a README, the sources it uses and its licenses
([REUSE](https://reuse.software/) compliant).

## Models

| | Printed | Model | |
|---|---|---|---|
| <img src="models/ivy-log-lampshade/renders/preview.jpg" width="180"> | <img src="models/ivy-log-lampshade/photos/v2-lit.jpg" width="110"> | [Ivy log lamp shade](models/ivy-log-lampshade/) | Lamp shade for a UK B22 lampholder: a broken-off oak log with climbing ivy, 110 mm wide, printed in wood PLA with a one-line wall and no supports; the deepest bark fissures show dark when lit |
| <img src="models/temperature-tower/renders/preview.jpg" width="180"> | | [Temperature tower](models/temperature-tower/) | Test print: finds the best nozzle temperature for thin single-line walls (220 to 190 °C in 5 °C steps), with stringing, blob and overhang tests |
| <img src="models/retraction-tower/renders/preview.jpg" width="180"> | | [Retraction tower](models/retraction-tower/) | Test print: finds the retraction length that strings least on thin single-line walls (2 to 8 mm), at the best temperature from the temperature tower |

## Working here

- Set up the tools on a new machine: [SETUP.md](SETUP.md)
- Start a new model: `tools/new-model.sh <model-name>`; the rules are in [models/README.md](models/README.md)
- Build, check and print: `make help` and `make -C models/<model-name> help`
- Pictures for a model's README: `blender --background --python tools/preview.py -- models/<model-name>`

## License

Models, renders and docs: CC-BY-SA-4.0; code: GPL-3.0-or-later; third-party parts under their own
licenses, listed in each model's README and `REUSE.toml`. Check with `reuse lint`.
