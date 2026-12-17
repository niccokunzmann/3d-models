---
name: no-google-chrome
description: Never open anything in Google Chrome; use Firefox for images/pages and an STL viewer (or Blender) for 3D files
metadata:
  type: feedback
  modified: 2026-12-17T10:25:35.034Z
---

Never open files or pages in Google Chrome, even though it is the system default for PNG (xdg-open picks Chrome). Open images and web pages with `firefox <file>` explicitly, and 3D files (STL etc.) in an STL viewer or Blender.

**Why:** the user said "use firefox or open stl viewer, never google" (2026-12-17).
**How to apply:** do not use xdg-open for images/HTML; call firefox directly. For models, use an STL viewer if installed, else Blender.
