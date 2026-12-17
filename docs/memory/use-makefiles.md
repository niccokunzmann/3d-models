---
name: use-makefiles
description: "3D repo: automate repeated tasks as Makefile targets; run long builds/renders in the background"
metadata:
  type: feedback
  modified: 2026-12-17T18:19:13.254Z
---

Repeated steps (build STL, renders, Cura slicing, support check, pictures, SD copy, lint) are Makefile targets: root `Makefile` and `models/<name>/Makefile` (`make help`). Add a target instead of running steps from memory/scratch scripts.

Long renders and model generation run in the background (start `make renders` without waiting on it).

**Why:** the user said "use a make file to automate tasks that you do from memory" and "do the rendering and 3d model generation in the background" (2026-12-17).

**How to apply:** before slicing or checking by hand, look for a make target; new recurring step -> new target + tools/ script. Support check = `make check` (Cura auto-support ON must generate none). Related: [[keep-model-versions]], [[gcode-printer-suffix]], [[sd-card-gcode-only]].
