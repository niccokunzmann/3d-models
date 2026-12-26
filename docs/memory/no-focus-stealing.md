---
name: no-focus-stealing
description: "Don't open windows (Firefox, F3D, Blender, Cura) unasked; they catch the user's typing focus in Qubes"
metadata:
  type: feedback
  modified: 2026-12-18T19:40:27.191Z
---

Windows that open while the user types catch the keyboard focus (Qubes dom0 gives new windows focus; minimizing from inside the VM with xdotool does not work, there is no window manager in the VM).

**Why:** the user was typing into Claude Code and keystrokes went to windows Claude opened.

**How to apply:** show pictures inline in the chat (Read the JPG) and also open them in ristretto (the user asked for that, see [[show-pictures-in-viewer]]); open Firefox, F3D, Blender or Cura only when the user asks. Firefox is set to load tabs from other programs in the background (browser.tabs.loadDivertedInBackground in the profile's user.js), so `firefox <file>` adds a tab without raising the window. Related: [[no-google-chrome]].
