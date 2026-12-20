---
name: flatpak-build-per-feature
description: "filament-calibration-wizard: after each new feature, build the flatpak in the background so the user can try it; keep coding while it builds"
metadata:
  type: feedback
  modified: 2026-12-20T12:33:10.872Z
---

After every new feature in ~/filament-calibration-wizard, start `make flatpak` (build + install for the user) in the background right away, so the user can try the desktop app.

**Why:** the user tests the desktop app, not the dev server; they noticed features (measuring pictures) missing because the installed flatpak was older than the code. On 2026-12-20 they said again: builds (and other long steps such as estimates, guides, screenshots, flatpak-test) must run in the background so that implementing and coding go on meanwhile; waiting for a build blocks the conversation.

**How to apply:** start the whole chain as ONE shell command without awaiting it (e.g. `make flatpak && make flatpak-test`, with .then(log)); a REPL script cannot start a second command after it has returned. Keep coding in the meantime and report the result when it arrives. Tell the user when it is installed (`flatpak run io.github.niccokunzmann.FilamentCalibrationWizard`), never open the window yourself unless asked, and never restart the app while it prints over USB. The desktop app is the main product now. Related: [[auto-commit-and-logs]], [[printer-usb-no-interrupt]].
