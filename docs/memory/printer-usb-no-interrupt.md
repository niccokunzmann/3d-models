---
name: printer-usb-no-interrupt
description: "never open the Vyper's USB serial port without asking: opening it can reset the printer and kill a running print"
metadata:
  type: feedback
  modified: 2026-12-19T17:14:49.626Z
---

The Anycubic Vyper is attached to the 3D qube by USB (/dev/ttyUSB*). Never open its serial port (no connect, no M105, no terminal programs) unless the user says it is idle and asks for it.

**Why:** the user said "printer is installed but it is printing, so do not interrupt". On Linux, opening the port raises DTR, which resets most Marlin boards and ends the print.

**How to apply:** only list ports (sysfs, list_ports) while it may be printing; test the USB code against the fake printer (fcwizard.fake_marlin). The wizard warns before connecting. Related: [[flatpak-build-per-feature]], [[pling-when-ready]].
