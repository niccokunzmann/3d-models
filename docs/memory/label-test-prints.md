---
name: label-test-prints
description: "Every test print carries a label on its foot/base naming the test and its parameters, e.g. TEMP 220-190C, RETRACT 8-14MM 40MM/S"
metadata:
  type: feedback
  modified: 2026-12-19T12:38:20.843Z
---

Every calibration/test print must be labeled on its foot (base plate) with what it is and its parameter range, e.g. "TEMP 220-190C" or "RETRACT 8-14MM 40MM/S" (raised text, readable on the printed part).

**Why:** the user said (2026-12-19) "the tests need to be labeled on foot the print, too. like temperature 190-220 or retraction ..." so printed tests can be told apart later without the file name.

**How to apply:** every test generator (repo models/*-test, towers, and the print-test-generator package) adds a raised label on the foot; the label is built from the same parameters as the file name. Related: [[parameters-in-file-names]], [[calibration-per-printer-filament]].
