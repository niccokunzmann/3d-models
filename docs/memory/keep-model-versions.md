---
name: keep-model-versions
description: "3D repo: models are versioned, every version kept; README shows only the latest and links to VERSIONS.md"
metadata:
  type: feedback
  modified: 2026-12-17T17:05:20.889Z
---

Every model version is kept: outputs named `<model>-v<N>...` (stl, blend, gcode+txt), finished versions committed and tagged `<model>-v<N>` (annotated), never overwrite an older version.

The model README shows only the latest version, with a link to its `VERSIONS.md` (version history table: version, date, tag link, what changed).

**Why:** the user said "this is version 1 of the lamp. please keep the versions" and "the readme should only show the latest version and from that you can get to the version history" (2026-12-17). The ivy lamp shade v1 is tag `ivy-log-lampshade-v1`.

**How to apply:** for a change to a finished model, raise VERSION in its generate.py (or name files v<N+1>), add a VERSIONS.md line, update the README, commit and tag. Related: [[reuse-licensing-per-model]], [[work-on-main]], [[gcode-printer-suffix]].
