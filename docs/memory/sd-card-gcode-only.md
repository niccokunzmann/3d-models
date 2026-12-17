---
name: sd-card-gcode-only
description: "Only .gcode files go onto the printer's SD card (VYPER-3D), at the top level (the Vyper can't read folders); settings .txt, STL etc. stay in export/"
metadata:
  type: feedback
  modified: 2026-12-17T18:59:34.667Z
---

Copy only the G-code file to the Anycubic Vyper SD card (FAT32, label VYPER-3D, automounts at /mnt/vyper-sd), and put it at the **top level of the card, never in a folder**: the Vyper cannot read G-code inside folders. The file name carries model, version and printer (`<model>-v<N>-anycubic-vyper.gcode`), which keeps the card navigable. The matching settings .txt, the STL and anything else stay in `models/<model>/export/` and are never put on the card.

**Why:** the user said only G-code goes on the card (2026-12-17); a folder per model was tried and the printer could not read the files inside it (2026-12-17).

**How to apply:** `make -C models/<model> sd` copies to the top of the card and verifies; then sync and unmount so it can be detached. Related: [[gcode-printer-suffix]], [[use-makefiles]].
