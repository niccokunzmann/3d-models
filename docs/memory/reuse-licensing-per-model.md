---
name: reuse-licensing-per-model
description: 3D repo must stay REUSE-compliant and publishable; one folder per model; own work CC-BY-SA-4.0 / code GPL-3.0-or-later; never NC/ND assets
metadata:
  type: project
  modified: 2026-12-17T09:12:42.680Z
---

/home/user/3D is a git repo meant to be legally published. Each model gets its own directory (models/<name>/, created with tools/new-model.sh), and every file, including third-party parts, must have REUSE 3.3-compliant license and copyright info (check with `reuse lint`).

Decisions (2026-12-17): own models, textures, renders and docs use CC-BY-SA-4.0; code uses GPL-3.0-or-later; third-party assets that are NonCommercial or NoDerivatives are never used. CC0, CC-BY and CC-BY-SA are OK.

**Why:** the user wants to publish the repository without legal problems.
**How to apply:** when importing from Sketchfab, Poly Pizza or Poly Haven, filter out NC/ND assets, keep the original in sources/, and record the author, SPDX license and URL in the model's REUSE.toml plus a credit line in its README. Full rules are in models/README.md and CLAUDE.md.
