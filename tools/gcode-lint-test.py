# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Self-test for tools/gcode-lint.py: small G-code files with one mistake each must be caught,
and a clean one must pass.   python3 tools/gcode-lint-test.py   (make test)"""
import os, subprocess, sys, tempfile

LINT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gcode-lint.py")
START = """;FLAVOR:Marlin
;TARGET_MACHINE.NAME:Anycubic Vyper
M140 S60
M190 S60
M104 S200
M109 S200
G21
G90
M82
G28
G92 E0
"""
BODY = """;LAYER:0
G0 F3600 X100 Y100 Z0.3
G1 F1200 X120 Y100 E0.8
;LAYER:1
G0 X100 Y100 Z0.4
G1 X120 Y100 E1.6
"""
END = """M104 S0
M140 S0
G91
G1 Z1
G90
G1 Y180 F2000
M84
"""
CASES = {   # name: (G-code, expected kind or None for clean)
    "clean": (START + BODY + END, None),
    "cold extrusion": (START.replace("M109 S200", "M109 S150").replace("M104 S200", "M104 S150") + BODY + END, "cold"),
    "extrude right after M104 (no wait)": (START.replace("M109 S200\n", "").replace("M104 S200", "M104 S200\nM105") + BODY + END, "cold"),
    "nozzle above the cap": (START.replace("M109 S200", "M109 S280") + BODY + END, "temp"),
    "bed above the cap": (START.replace("M190 S60", "M190 S120") + BODY + END, "temp"),
    "Z goes down into the print": (START + BODY + "G0 Z0.2\n" + END, "collision"),
    "layer lower than the one before": (START + BODY + ";LAYER:2\nG0 X100 Y100 Z0.35\nG1 X120 Y100 E2.4\n" + END, "collision"),
    "X outside the bed": (START + BODY.replace("X120 Y100 E1.6", "X300 Y100 E1.6") + END, "bounds"),
    "relative Y past the end": (START + BODY + END.replace("G90\nG1 Y180", "G1 Y180\nG90"), "bounds"),
    "move before homing": (START.replace("G28\n", "") + BODY + END, "home"),
    "cold extrusion allowed (M302)": (START + "M302 S0\n" + BODY + END, "forbidden"),
    "EEPROM write": (START + BODY + "M500\n" + END, "forbidden"),
    "inches": (START.replace("G21", "G20") + BODY + END, "units"),
    "huge retraction": (START + BODY + "G1 F2400 E-20\n" + END, "retract"),
    "blob": (START + BODY + "G1 X121 Y100 E30\n" + END, "flow"),
    "too cold to print well": (START.replace("M109 S200", "M109 S175").replace("M104 S200", "M104 S175") + BODY + END, "under-temp"),
}
bad = 0
with tempfile.TemporaryDirectory() as d:
    for name, (g, kind) in CASES.items():
        f = os.path.join(d, "case-anycubic-vyper.gcode")
        open(f, "w").write(g)
        r = subprocess.run([sys.executable, "-I", LINT, f], capture_output=True, text=True)
        found = [ln.split(": ", 1)[1].split()[0] for ln in r.stdout.splitlines()[1:] if ": " in ln and not ln.strip().startswith("(")]
        ok = (r.returncode == 0) if kind is None else (r.returncode == 1 and kind in found)
        print("%-4s %-38s expected %-11s got %s" % ("ok" if ok else "FAIL", name, kind or "clean", ", ".join(found) or "clean"))
        bad += not ok
print("all %d cases passed" % len(CASES) if not bad else "%d of %d cases FAILED" % (bad, len(CASES)))
sys.exit(1 if bad else 0)
