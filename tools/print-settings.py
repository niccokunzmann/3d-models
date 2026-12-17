# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Write the human-readable print settings next to a G-code file.
   python3 tools/print-settings.py settings.json file.gcode notes.txt out.txt [key=value ...]
notes.txt: first line is the title; lines "Key: value" go into the header (Printer, Slicer,
Filament, ...); everything after a blank line is copied to the end ("Fitting and use")."""
import json, os, re, sys
cfg = json.load(open(sys.argv[1])); gcode, notes, out = sys.argv[2:5]
s = dict(cfg["global"]); s.update(cfg["extruders"]["0"]); s.update(dict(a.split("=", 1) for a in sys.argv[5:]))
info = {}; layers = 0
for line in open(gcode, errors="replace"):
    if line.startswith(";TIME:"): info["t"] = int(float(line[6:]))
    elif line.startswith(";Filament used:"): info["fil"] = line.split(":", 1)[1].strip()
    elif line.startswith(";MAXZ:"): info["z"] = float(line[6:])
    elif line.startswith(";LAYER:"): layers += 1
title, *rest = open(notes).read().split("\n")
head, tail = [], []
cur = head
for l in rest:
    if cur is head and not l.strip() and head: cur = tail; continue
    cur.append(l)
on = lambda k: "on" if str(s.get(k)).lower() == "true" else "off"
t = info.get("t", 0)
fil = re.sub(r"m$", "", info.get("fil", "?"))
L = [title, "=" * len(title), "G-code:    " + os.path.basename(gcode)] + [l for l in head if l.strip()]
L += ["Estimate:  %d h %02d min, %.1f m filament, %.1f mm tall, %d layers" % (t // 3600, t % 3600 // 60, float(fil or 0), info.get("z", 0), layers), ""]
L += ["Temperature",
      "  Nozzle                 %s C (first layer %s C)" % (s.get("material_print_temperature"), s.get("material_print_temperature_layer_0")),
      "  Bed                    %s C" % s.get("material_bed_temperature"),
      "  Fan                    %s %%" % s.get("cool_fan_speed"), "",
      "Layers",
      "  Layer height           %s mm" % s.get("layer_height"),
      "  First layer height     %s mm" % s.get("layer_height_0"), "",
      "Walls",
      "  Wall line count        %s" % s.get("wall_line_count"),
      "  Wall line width        %s mm" % s.get("wall_line_width"),
      "  Print thin walls       %s" % on("fill_outline_gaps"),
      "  Spiralize / vase mode  %s" % on("magic_spiralize").upper(), "",
      "Top / bottom / infill",
      "  Top/bottom thickness   %s mm" % s.get("top_bottom_thickness"),
      "  Infill                 %s %%" % s.get("infill_sparse_density"), "",
      "Speed",
      "  Print                  %s mm/s" % s.get("speed_print"),
      "  Outer wall             %s mm/s" % s.get("speed_wall_0"),
      "  Inner wall             %s mm/s" % s.get("speed_wall_x"),
      "  Top/bottom             %s mm/s" % s.get("speed_topbottom"),
      "  First layer            %s mm/s" % s.get("speed_layer_0"),
      "  Travel                 %s mm/s" % s.get("speed_travel"), "",
      "Retraction",
      "  Enabled                %s, %s mm at %s mm/s, Z hop %s" % ("yes" if on("retraction_enable") == "on" else "no", s.get("retraction_amount"), s.get("retraction_speed"), on("retraction_hop_enabled")), "",
      "Support and adhesion",
      "  Support                %s (make check: Cura generates none even with support switched on)" % on("support_enable").upper(),
      "  Adhesion               %s" % s.get("adhesion_type"), ""]
L += tail
open(out, "w").write("\n".join(L).rstrip() + "\n")
print("wrote", out)
