# Models

One folder per model: `models/<model-name>/` (lowercase, hyphens). Create it with

    tools/new-model.sh <model-name>

Layout:

    models/<model-name>/
      README.md      what it is + Credits (attribution for every third-party part)
      REUSE.toml     license + copyright of every file, incl. third-party parts
      <model-name>.blend
      sources/       untouched third-party downloads (one entry each in REUSE.toml)
      export/        .glb / .fbx deliveries
      renders/       preview images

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
