# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Slice an STL with the CuraEngine inside the Cura flatpak, with settings saved as JSON.
   python3 tools/cura-slice.py settings.json model.stl out.gcode [key=value ...]
key=value overrides a setting (e.g. support_enable=True layer_height=0.1). The machine
definition is the Anycubic Vyper's; settings.json comes from tools/cura-settings-from-log.py."""
import json, os, subprocess, sys, time
cfg = json.load(open(sys.argv[1])); stl, out = os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
over = dict(a.split("=", 1) for a in sys.argv[4:])
R = "/app/cura/share/cura/resources"
machine = cfg.get("machine", "anycubic_vyper")
args = ["flatpak", "run", "--user", "--filesystem=home", "--filesystem=/tmp",
        "--env=CURA_ENGINE_SEARCH_PATH=%s/definitions:%s/extruders" % (R, R), "--command=sh", "com.ultimaker.cura", "-c",
        'cd /app/cura && exec /lib64/ld-linux-x86-64.so.2 --library-path /app/cura ./CuraEngine "$@"', "sh",
        "slice", "-v", "-j", "%s/definitions/%s.def.json" % (R, machine)]
g = dict(cfg["global"]); e = dict(cfg["extruders"]["0"]); e.pop("extruder_nr", None)
for k, v in over.items():
    if k in e: e[k] = v
    if k in g or k not in e: g[k] = v
for k, v in g.items():
    args += ["-s", "%s=%s" % (k, v)]
args += ["-e0", "-j", "%s/extruders/%s_extruder_0.def.json" % (R, machine)]
for k, v in e.items():
    args += ["-s", "%s=%s" % (k, v)]
args += ["-l", stl, "-s", "extruder_nr=0", "-s", "center_object=True", "-o", out]
t = time.time()
p = subprocess.run(args, capture_output=True, text=True)
print("sliced", os.path.basename(stl), "->", os.path.basename(out), "exit", p.returncode, "in", round(time.time() - t), "s")
if p.returncode:
    print((p.stdout + p.stderr)[-3000:]); sys.exit(p.returncode)
