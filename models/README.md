# Models

One folder per model: `models/<model-name>/` (lowercase, hyphens). Create it with

    tools/new-model.sh <model-name>

Layout:

    models/<model-name>/
      README.md      the latest version: what it is + Credits (attribution for every third-party part)
      VERSIONS.md    version history, one line per version with its git tag
      REUSE.toml     license + copyright of every file, incl. third-party parts
      <model-name>.blend
      sources/       untouched third-party downloads (one entry each in REUSE.toml)
      export/        .glb / .fbx deliveries
      renders/       preview images, shown in the README

## Versions

Models are versioned, and every version is kept:

- Outputs carry the version in their name: `<model-name>-v<N>.stl`, `<model-name>-v<N>.blend`,
  `<model-name>-v<N>-<printer>.gcode` (+ `.txt` with the settings). A new version gets new files;
  old ones are not overwritten or deleted.
- A model whose point is a parameter (test towers, or a print with a slicer override) puts it into the
  name after the version: `<model-name>-v<N>-<parameters>.stl` and `<model-name>-v<N>-<parameters>-<printer>.gcode`,
  e.g. `retraction-tower-v2-8-14mm-40mms-anycubic-vyper.gcode` (8 to 14 mm at 40 mm/s) or
  `temperature-tower-v1-220-190C-anycubic-vyper.gcode` (220 down to 190 °C). Units in the name (mm, mms, C).
  The Makefile builds the name from its variables, so changing a parameter gives a new file.
- When a version is done (e.g. printed), commit it and tag it `<model-name>-v<N>`
  (annotated tag) so its sources, renders and settings stay reachable.
- The model README describes only the **latest** version and links to `VERSIONS.md`, the version
  history: version, date, tag, what changed (newest first).

## Pictures

Every model README shows pictures, saved in its `renders/` folder and committed.
Pictures are **JPG, small** so the READMEs load fast (renders at most 800 px on the long side,
quality about 82; no PNG):

- `renders/preview.jpg`: one small picture (about 480 px) for the gallery in the top-level README
- `renders/views.jpg` (front, back, top) and `renders/overhangs.jpg` (red = needs support when
  printed): `blender --background --python tools/preview.py -- models/<model-name>`
  (reads `export/*.stl`, else `export/*.glb`, else the .blend; writes `preview.jpg` only if there is none)
- Final renders from Blender, e.g. `renders/main.jpg`
- For printed models, the sliced layers:
  `.venv/bin/python tools/gcode-layers.py export/<file>.gcode renders/layers.jpg 0.3,10.1,50.1`
- Add the model with its `preview.jpg` to the table in the top-level README.md

## License rules (REUSE 3.3, checked with `reuse lint`)

- Own work: **CC-BY-SA-4.0** (models, textures, renders, docs), **GPL-3.0-or-later** (code).
- Third-party parts allowed only under licenses that permit modification and
  commercial use: **CC0-1.0, CC-BY-3.0/4.0, CC-BY-SA-3.0/4.0** (and other free
  licenses compatible with CC-BY-SA-4.0). **Never NC (NonCommercial) or ND (NoDerivatives).**
- Every third-party part: SPDX license, copyright holder (author), source URL in
  REUSE.toml, and a credit line in the model README (title, author, source, license, "modified").
- Files that contain third-party parts (the .blend, exports, renders) carry a combined
  license expression, e.g. `CC-BY-SA-4.0 AND CC0-1.0 AND CC-BY-4.0`.
- Add the license text with `reuse download <SPDX-ID>` when a new license is first used;
  remove license texts nobody uses anymore.
- AI-generated meshes/images (Tripo, Higgsfield, ...): record the tool and check its terms
  allow publishing under CC-BY-SA-4.0 before using them.
