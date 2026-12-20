---
name: update-static-pictures
description: "wizard: after a test model changes, always regenerate the measuring pictures, estimates and screenshots, in the background"
metadata:
  type: feedback
  modified: 2026-12-20T15:36:00.307Z
---

When a test model in the filament-calibration-wizard changes, always regenerate what the app shows from it: the measuring pictures (`make guides`), the time/filament estimates (`make estimates STEPS=<changed steps>`) and the screenshots (`make screenshots`), then rebuild the flatpak and restart the app (only when no USB print is running).

**Why:** the user saw the old pictures in the app after a model change and said "update the static pictures from the new images - always do that but if it takes long, do it in the background and let me not wait for it except if I state so" (2026-12-20).

**How to apply:** start these in the background right after the model change is committed; keep working and report when they are done. Only wait for them if the user asks. Related: [[flatpak-build-per-feature]], [[minimal-test-prints]].
