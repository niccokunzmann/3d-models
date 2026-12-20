---
name: minimal-test-prints
description: "test prints are as small and fast as possible: no infill unless needed, base only joins the parts, short levels"
metadata:
  type: feedback
  modified: 2026-12-20T15:30:05.047Z
---

Test models (calibration prints in the filament-calibration-wizard and the 3D repo) must print as fast as possible:
- Leave infill out when it is not needed (0 % fill density; also set PrusaSlicer solid_infill_below_area=0, otherwise small cross-sections are filled solid anyway).
- The base only joins the parts (a narrow strip), no big plate.
- Levels only as tall as the measurement needs (room for a label), small overhangs, thin pins with a wider foot for stability.
- One tower with a flat or round side for the numbers plus a small pin/tower for strings, instead of two big towers.
- **Every level is labelled with its value** (engraved on the print, e.g. the flow 5..15 on the volumetric-flow vase): a rule for all test prints, also future ones.
- Smallest shape that still measures right: e.g. the volumetric-flow test is a 40 mm round vase (no corners, so the speed holds), not a 170 mm serpentine.

**Why:** the user said "as a rule- leave infill out when it is not needed, especially for the test models" and "it should be enough if the base connects both towers ... apply these guidelines to other prints also so that we minimize the time for each test" (2026-12-20). On the volumetric-flow test: "this is a rule - always label the layers. Also make sure they are minimal - correct first this model ... then correct all future models according to the minimality requirements" (2026-12-20).

**How to apply:** when designing or changing any test print, check infill, base and height; compare print time before and after with a slice. Related: [[label-test-prints]], [[calibration-per-printer-filament]].
