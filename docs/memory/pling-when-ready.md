---
name: pling-when-ready
description: play a sound (paplay complete.oga) when a print is on the SD card and the card is unmounted
metadata:
  type: feedback
  modified: 2026-12-18T22:25:13.033Z
---

When a G-code is on the SD card and the card is synced and unmounted, play a sound:
`paplay /usr/share/sounds/freedesktop/stereo/complete.oga`.

**Why:** the user asked "pling when I can print" (2026-12-18), so they don't have to watch the chat.

**How to apply:** after `make sd` + sync + umount succeeds; also fine for other long waits the user is waiting on. Related: [[sd-card-gcode-only]], [[no-focus-stealing]].
