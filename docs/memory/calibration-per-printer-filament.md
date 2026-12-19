---
name: calibration-per-printer-filament
description: calibration test prints run per printer and per filament; results recorded as YAML in calibration/results/<printer>/<filament>.yaml
metadata:
  type: project
  modified: 2026-12-19T11:24:01.167Z
---

The user wants every calibration test (temperature/retraction towers, overhang, wall, size, fit test) runnable for each printer and each filament, with results in a structured file (YAML): calibration/results/<printer>/<filament>.yaml, filled from their caliper measurements (they have a measuring tool). Tests must stay minimal (little filament/time). Set up 2026-12-19; see calibration/README.md.

**Why:** compare printers/filaments and derive slicer settings (temperature, retraction, xy offset, fit gap, overhang limit) from measurements.

**How to apply:** new tests go into calibration (tools/calibration.mk, a key in tools/calibration.py new/report); when the user reports measurements, write them into the YAML and run make -C calibration report. Related: [[parameters-in-file-names]], [[log-filament-per-print]].
