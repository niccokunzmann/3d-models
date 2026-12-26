---
name: show-pictures-in-viewer
description: Always open pictures I show (sketches, renders) in the image viewer ristretto as well as inline
metadata:
  type: feedback
---

When showing the user a picture (sketch, render, photo, preview), also open it in the image viewer:
`nohup ristretto <file> >/dev/null 2>&1 &` (never xdg-open: PNG defaulted to Chrome).

**Why:** the user said "open the sketch with the image viewer, always show the pictures" (2026-12-21).
**How to apply:** this is the one exception to [[no-focus-stealing]]: pictures go to ristretto every time; other
windows (Firefox, F3D, Blender, Cura) still only when asked. Several pictures: pass them all to one ristretto call.
Related: [[no-google-chrome]].
