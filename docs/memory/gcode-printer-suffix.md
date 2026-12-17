---
name: gcode-printer-suffix
description: "G-code file names must end with the printer model, e.g. <model>-anycubic-vyper.gcode"
metadata:
  type: feedback
  modified: 2026-12-17T12:56:33.103Z
---

Every G-code file I write ends with the printer model in its name: `<model-name>-anycubic-vyper.gcode` (the user's printer is an Anycubic Vyper, 0.4 mm nozzle). Cura's own default is an "AV_" prefix instead, which the user does not want as the only marker.

**Why:** the user asked for it explicitly (2026-12-17), so files for different printers can't be mixed up.

**How to apply:** name sliced output `models/<model>/export/<model>-<printer-model>.gcode`; if another printer is used, put that model at the end instead. Related: [[reuse-licensing-per-model]].
