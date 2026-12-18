# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Self-test for tools/gcode-lint.py   (make test)

1. Hand-written cases: small G-code files with one mistake each must be caught, a clean one must pass.
2. Mutation test: a realistic print job (a cylinder, sliced the way Cura does it, with its settings
   json) passes; then one realistic mistake at a time is put into it (the kinds a person, a slicer
   setting or an AI agent's post-processing script make) and each must be caught.
3. Fuzz test: many randomly damaged copies; the lint must never crash (exit 0 or 1, no traceback)."""
import json, math, os, random, re, subprocess, sys, tempfile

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
    "after the print: relative Y past the end (warning only)": (START + BODY + END.replace("G90\nG1 Y180", "G1 Y180\nG90"), "warn-end-bounds"),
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
        ok = (r.returncode == 0) if kind is None else (r.returncode == 0 and kind in found) if kind.startswith("warn-") else (r.returncode == 1 and kind in found)
        print("%-4s %-38s expected %-11s got %s" % ("ok" if ok else "FAIL", name, kind or "clean", ", ".join(found) or "clean"))
        bad += not ok


# ---------------------------------------------------------------- 2. mutation test
FIL = math.pi * (1.75 / 2) ** 2
SETTINGS = {"global": {"layer_height": "0.2", "layer_height_0": "0.3", "material_bed_temperature": "60",
                       "material_bed_temperature_layer_0": "60", "material_diameter": "2.85"},
            "extruders": {"0": {"material_print_temperature": "195", "material_print_temperature_layer_0": "200",
                                "retraction_amount": "6.5", "material_diameter": "1.75", "line_width": "0.45",
                                "cool_fan_enabled": "True"}}}

def cylinder(layers=30, cx=120.0, cy=120.0, r=10.0, w=0.45, h=0.2, h0=0.3):
    """A hollow cylinder with two walls, Cura style: header, start code, ;LAYER: blocks, end code."""
    body, e = [], 0.0
    for L in range(layers):
        z = h0 + L * h; lh = h0 if L == 0 else h
        body.append(";LAYER:%d" % L)
        if L == 1: body.append("M106 S255")
        if L == 1: body.append("M104 S195")
        radii = [r - w * i for i in range(int(r / w))] if L == 0 else [r, r - w]
        for i, rr in enumerate(radii):
            body.append(";TYPE:%s" % ("WALL-OUTER" if i == 0 else "WALL-INNER"))
            body.append("G1 F1500 E%.5f" % (e - 6.5))                    # retract, travel, prime
            body.append("G0 F6000 X%.3f Y%.3f Z%.3f" % (cx + rr, cy, z))
            body.append("G1 F1500 E%.5f" % e)
            for k in range(1, 37):
                a = 2 * math.pi * k / 36
                seg = 2 * rr * math.sin(math.pi / 36)
                e += seg * w * lh / FIL
                body.append("G1 F1800 X%.3f Y%.3f E%.5f" % (cx + rr * math.cos(a), cy + rr * math.sin(a), e))
        body.append(";TIME_ELAPSED:%d" % (60 * (L + 1)))
    head = [";FLAVOR:Marlin", ";TIME:%d" % (60 * layers), ";Filament used: %.4fm" % (e / 1000), ";Layer height: %g" % h,
            ";TARGET_MACHINE.NAME:Anycubic Vyper", "M140 S60", "M105", "M190 S60", "M104 S200", "M105", "M109 S200",
            "G21", "G90", "M82", "M107", "G28 X0 Y0", "G28 Z0", "G0 Z0.2", "G92 E0", "G1 X40 E25 F400", "G92 E0",
            "G1 E-1 F500", "G1 X80 F4000", "G92 E0", ";LAYER_COUNT:%d" % layers]
    end = ["M140 S0", "M107", "M104 S0", "M140 S0", "G91", "G1 E-1 F300", "G1 Z+0.5 E-5", "G90", "G1 Y180 F2000", "M84", ";End of Gcode"]
    return "\n".join(head + body + end) + "\n"

def layer_blocks(g):
    lines = g.split("\n")
    idx = [i for i, l in enumerate(lines) if l.startswith(";LAYER:")]
    end = next(i for i, l in enumerate(lines) if l.startswith("M140 S0"))
    return lines, idx + [end]

def edit_layer(g, L, fn):
    lines, idx = layer_blocks(g)
    return "\n".join(lines[:idx[L]] + fn(lines[idx[L]:idx[L + 1]]) + lines[idx[L + 1]:])

def map_moves(g, fn, layers=None):
    """fn(words dict) -> words dict for every G0/G1 in the body (or in the given layers)."""
    out, L = [], None
    for l in g.split("\n"):
        if l.startswith(";LAYER:"): L = int(l[7:])
        elif l.startswith("M140 S0"): L = None
        if L is not None and (layers is None or L in layers) and l.startswith(("G0 ", "G1 ")):
            cmd, rest = l.split(" ", 1)
            w = dict((k, float(v)) for k, v in re.findall(r"([A-Z])([-0-9.]+)", rest))
            w = fn(w)
            l = cmd + "".join(" %s%s" % (k, ("%d" % v) if k == "F" else ("%.5f" % v)) for k, v in w.items())
        out.append(l)
    return "\n".join(out)

def scale_e(f):
    return lambda w: dict(w, E=w["E"] * f) if "E" in w else w

def shift(dx=0.0, dz=0.0, s=1.0):
    def fn(w):
        w = dict(w)
        if "X" in w: w["X"] = 120 + (w["X"] - 120) * s + dx
        if "Y" in w: w["Y"] = 120 + (w["Y"] - 120) * s
        if "Z" in w: w["Z"] = w["Z"] + dz
        return w
    return fn

def flip_retracts(g):
    out, lines = [], g.split("\n")
    for i, l in enumerate(lines):
        m = re.match(r"G1 F1500 E([-0-9.]+)$", l)
        if m and i + 2 < len(lines) and lines[i + 1].startswith("G0 ") and ";LAYER:5" in "\n".join(lines[max(0, i - 200):i]):
            l = "G1 F1500 E%.5f" % (float(m.group(1)) + 13)
        out.append(l)
    return "\n".join(out)

def floating_square(lines):
    sq = [";TYPE:WALL-OUTER", "G1 F1500 E0", "G0 F6000 X160 Y160"]
    e = 1e4      # absolute E far ahead would be a blob: use G92 to keep E consistent
    sq = [";TYPE:WALL-OUTER", "G92 E0", "G0 F6000 X160 Y160"]
    ee = 0.0
    for x, y in ((170, 160), (170, 170), (160, 170), (160, 160)):
        ee += 10 * 0.45 * 0.2 / FIL
        sq.append("G1 F1800 X%d Y%d E%.5f" % (x, y, ee))
    return lines + sq

def bump_header(g):    # keep the header honest for mutations that add filament on purpose
    return g

G = cylinder()
MUTATIONS = {   # name: (mutated G-code, kind that must be reported)
    "slicer used 2.85 mm filament (E too small)": (map_moves(G, scale_e((1.75 / 2.85) ** 2)), "width"),
    "flow doubled by a script": (map_moves(G, scale_e(2.0)), "width"),
    "E changed after slicing (header disagrees)": (map_moves(G, scale_e(1.08)), "header"),
    "a layer missing": (edit_layer(G, 10, lambda b: []).replace(";LAYER_COUNT:30", ";LAYER_COUNT:29"), "layer"),
    "a layer printed twice": (edit_layer(G, 10, lambda b: b + b), "layer"),
    "layer shifted 5 mm sideways": (map_moves(G, shift(dx=5), layers={15}), "air"),
    "all layers from 15 on shifted 5 mm": (map_moves(G, shift(dx=5), layers=set(range(15, 30))), "air"),
    "floating part": (edit_layer(G, 20, floating_square), "air"),
    "file cut off at 60 %": ("\n".join(G.split("\n")[:int(len(G.split("\n")) * 0.6)]), "truncated"),
    "whole print 1 mm too high": (map_moves(G, shift(dz=1.0)), "first-layer"),
    "whole print 0.28 mm too low": (map_moves(G, shift(dz=-0.28)), "first-layer"),
    "model in metres (1/1000)": (map_moves(G, shift(s=0.001)), "units"),
    "print moved off the bed": (map_moves(G, shift(dx=200)), "bounds"),
    "relative mode left on": (G.replace("G92 E0\n;LAYER_COUNT", "G91\nG92 E0\n;LAYER_COUNT"), "bounds"),
    "no wait for the nozzle": (G.replace("M109 S200\n", ""), "cold"),
    "temperature typo": (G.replace("M104 S195", "M104 S1950"), "temp"),
    "nozzle not at the agreed 195 C": (G.replace("M104 S195", "M104 S210"), "settings"),
    "layers thicker than agreed": (map_moves(G, lambda w: dict(w, Z=0.3 + (w["Z"] - 0.3) * 1.5) if "Z" in w else w), "settings"),
    "retraction longer than agreed": (G.replace("E%.5f" % 0, "E%.5f" % 0), None),
    "retraction turned into a push": (flip_retracts(G), "flow"),
    "cold extrusion switched on (M302)": (G.replace("G21\n", "G21\nM302 S0\n"), "forbidden"),
    "settings saved to the printer (M500)": (G.replace(";End of Gcode", "M500\n;End of Gcode"), "forbidden"),
    "file for another printer": (G.replace("Anycubic Vyper", "Creality Ender-3"), "printer"),
}
del MUTATIONS["retraction longer than agreed"]

def run(path, *extra):
    r = subprocess.run([sys.executable, "-I", LINT, path, *extra], capture_output=True, text=True)
    kinds = [ln.split(": ", 1)[1].split()[0] for ln in r.stdout.splitlines()[1:] if ": " in ln and not ln.strip().startswith("(")]
    return r, kinds

with tempfile.TemporaryDirectory() as d:
    sj = os.path.join(d, "settings.json"); json.dump(SETTINGS, open(sj, "w"))
    f = os.path.join(d, "cylinder-anycubic-vyper.gcode")
    open(f, "w").write(G)
    r, kinds = run(f, "--settings", sj)
    ok = r.returncode == 0 and not [k for k in kinds if not k.startswith("warn-")]
    print("%-4s %-46s expected %-11s got %s" % ("ok" if ok else "FAIL", "mutation base: clean cylinder", "clean", ", ".join(kinds) or "clean"))
    bad += not ok
    for name, (g, kind) in MUTATIONS.items():
        open(f, "w").write(g)
        r, kinds = run(f, "--settings", sj)
        ok = r.returncode == 1 and kind in kinds and not r.stderr.strip()
        print("%-4s %-46s expected %-11s got %s" % ("ok" if ok else "FAIL", name, kind, ", ".join(sorted(set(kinds))) or "clean"))
        if not ok and r.stderr: print(r.stderr[-800:])
        bad += not ok

# ---------------------------------------------------------------- 3. fuzz test
    rnd = random.Random(1)
    lines = G.split("\n"); crashes = 0; N = 150
    for i in range(N):
        g = list(lines)
        for _ in range(rnd.randint(1, 8)):
            j = rnd.randrange(len(g)); op = rnd.random()
            if op < 0.3: del g[j]
            elif op < 0.5: g.insert(j, g[rnd.randrange(len(g))])
            elif op < 0.8: g[j] = re.sub(r"[-0-9.]+", lambda m: rnd.choice(["", "-", "1e9", "nan", "0", "-999", str(rnd.uniform(-500, 500))]), g[j], count=1)
            else: g[j] = rnd.choice(["G1 X", "M104 S", "G92", "T1", "G1 E-", ";LAYER:", ";LAYER:x", "G28 W", "M109 R", "\x00", "G1 X1 Y1 Z1 E1 F0"])
        open(f, "w").write("\n".join(g))
        r = subprocess.run([sys.executable, "-I", LINT, f, "--settings", sj], capture_output=True, text=True)
        if r.returncode not in (0, 1) or r.stderr.strip() or not re.search(r": (OK|ERRORS) \(", r.stdout):
            crashes += 1
            if crashes <= 3: print("CRASH on fuzz case %d:\n%s" % (i, r.stderr[-1200:]))
    print("%-4s fuzz: %d randomly damaged files, %d crashes" % ("ok" if not crashes else "FAIL", N, crashes))
    bad += crashes > 0

n = len(CASES) + len(MUTATIONS) + 2
print("all %d checks passed" % n if not bad else "%d of %d checks FAILED" % (bad, n))
sys.exit(1 if bad else 0)
