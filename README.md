# 3D models

3D models designed with Blender and Claude, meant to be shared: every model has its own folder
under `models/` with pictures, a README, the sources it uses and its licenses
([REUSE](https://reuse.software/) compliant).

## Models

| | Model | |
|---|---|---|
| <img src="models/ivy-log-lampshade/renders/preview.jpg" width="180"> | [Ivy log lamp shade](models/ivy-log-lampshade/) | Lamp shade for a UK B22 lampholder: a broken-off log with climbing ivy, printed in wood PLA with a single wall and no supports |

## Working here

- Set up the tools on a new machine: [SETUP.md](SETUP.md)
- Start a new model: `tools/new-model.sh <model-name>`; the rules are in [models/README.md](models/README.md)
- Pictures for a model's README: `blender --background --python tools/preview.py -- models/<model-name>`

## License

Models, renders and docs: CC-BY-SA-4.0; code: GPL-3.0-or-later; third-party parts under their own
licenses, listed in each model's README and `REUSE.toml`. Check with `reuse lint`.
