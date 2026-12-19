---
name: flatpak-build-per-feature
description: "filament-calibration-wizard: after each new feature, build the flatpak in the background so the user can try it"
metadata:
  type: feedback
  modified: 2026-12-19T17:14:49.622Z
---

After every new feature in ~/filament-calibration-wizard, start `make flatpak` (build + install for the user) in the background right away, so the user can try the desktop app.

**Why:** the user tests the desktop app, not the dev server; they noticed features (measuring pictures) missing because the installed flatpak was older than the code.

**How to apply:** run the build without awaiting it, tell the user when it is installed (`flatpak run io.github.niccokunzmann.FilamentCalibrationWizard`), never open the window yourself. The desktop app is the main product now; the Docker/web version is secondary. Related: [[auto-commit-and-logs]], [[printer-usb-no-interrupt]].
