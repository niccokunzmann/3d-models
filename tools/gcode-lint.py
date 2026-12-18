# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""G-code lint: replay a print job on a model of the printer and report anything that a mistake
(by a person, a slicer or an AI agent) could have put in it. Marlin flavour, as Cura writes it.

    python3 tools/gcode-lint.py file.gcode [more.gcode ...] [--printer anycubic-vyper] [--nozzle-max 230 ...]

Exit code 1 if any ERROR. The printer model tracks: absolute/relative moves (G90/G91, M82/M83, G92),
homing (G28), position, nozzle and bed temperature over time (M104/M109/M140/M190, heating and
cooling at a limited rate), fan, feed rates and the height already printed.

ERRORs
  units      inches (G20)
  home       a move on an axis that was never homed
  bounds     the head leaves the build volume (X, Y, Z of the printer)
  collision  the nozzle goes lower than something already printed (Z goes down after printing)
  layer      a layer starts lower than the layer before
  temp       nozzle or bed set above the cap (printer or material), or a negative temperature
  cold       the extruder moves (extrude or retract) while the nozzle is below the cold-extrusion
             limit (Marlin refuses this: EXTRUDE_MINTEMP, 170 C)
  under-temp extruding below the material's lowest print temperature
  retract    one retraction longer than --max-retract mm
  flow       far too much filament for the length of a move (a blob or a wrong diameter)
  forbidden  commands that change the printer itself or switch safety off (M302, M500, M502, M92,
             M211, M851, M206, M303, M999, ...)
  printer    the file is for another printer (name in the file name / TARGET_MACHINE)
WARNings
  unknown commands, bed not heated before the first extrusion, very fast moves, heaters still on at
  the end, fat purge lines in the start code.
"""
import argparse, math, os, re, sys

PRINTERS = {   # from the Cura machine definition (build volume) and the printer's firmware limits
    "anycubic-vyper": dict(name="Anycubic Vyper", x=250.0, y=255.0, z=265.0, nozzle_max=260, bed_max=110,
                           max_speed=300.0, max_z_speed=20.0),
}
MATERIALS = {  # print window of the filament
    "pla": dict(nozzle_min=180, nozzle_max=230, bed_max=80),
}
FORBIDDEN = {"M302": "allows cold extrusion", "M500": "writes settings to EEPROM", "M502": "factory reset",
             "M92": "changes steps per mm", "M211": "switches software endstops", "M851": "changes probe offset",
             "M206": "changes home offset", "M303": "PID autotune", "M999": "restart after error",
             "M120": "enables endstops", "M121": "disables endstops", "M907": "motor current",
             "M18": None, "M112": "emergency stop"}
FORBIDDEN.pop("M18")
KNOWN = {"G0", "G1", "G4", "G20", "G21", "G28", "G90", "G91", "G92", "M82", "M83", "M84", "M104", "M105", "M106",
         "M107", "M109", "M117", "M118", "M140", "M190", "M300", "M400", "M18", "M73", "M204", "M205",
         "M201", "M203", "M220", "M221", "M486"}
WORD = re.compile(r"([A-Z])([-+]?[0-9]*\.?[0-9]+)")

def lint(path, a):
    pr, mat = PRINTERS[a.printer], MATERIALS[a.material]
    noz_cap = min(pr["nozzle_max"], a.nozzle_max or mat["nozzle_max"])
    bed_cap = min(pr["bed_max"], a.bed_max or mat["bed_max"])
    noz_min = a.nozzle_min or mat["nozzle_min"]
    errs, warns, counts = [], [], {}
    def report(kind, lst, n, msg):
        counts[kind] = counts.get(kind, 0) + 1
        if counts[kind] <= a.show: lst.append("%s:%d: %s %s" % (os.path.basename(path), n, kind, msg))
    def err(kind, n, msg): report(kind, errs, n, msg)
    def warn(kind, n, msg): report("warn-" + kind, warns, n, msg)

    base = os.path.basename(path)
    if not base.endswith("-" + a.printer + ".gcode"):
        err("printer", 0, "file name does not end with -%s.gcode" % a.printer)
    absxyz, abse = True, True
    pos = {"X": 0.0, "Y": 0.0, "Z": 0.0, "E": 0.0}
    homed = {"X": False, "Y": False, "Z": False}
    noz_t = bed_t = 0.0          # targets
    noz = bed = 20.0             # modelled actual temperatures
    t = 0.0; feed = 1500.0       # time (s) and feed rate (mm/min)
    max_print_z = None; layer = None; layer_z = None; last_layer_z = None
    in_body = False; extruded_once = False; e_peak = 0.0
    fil_area = math.pi * (a.filament / 2) ** 2
    def advance(dt):
        nonlocal noz, bed, t
        t += dt
        for name in ("noz", "bed"):
            cur, tgt = (noz, noz_t) if name == "noz" else (bed, bed_t)
            if tgt > cur: cur = min(tgt, cur + a.heat_rate * dt)      # slow heating (pessimistic for "is it hot")
            else: cur = max(tgt, cur - a.cool_rate * dt)              # fast cooling (pessimistic too)
            if name == "noz": noz = cur
            else: bed = cur
    with open(path, errors="replace") as fh:
        for n, raw in enumerate(fh, 1):
            if raw.startswith(";"):
                if raw.startswith(";TARGET_MACHINE.NAME:") and raw[21:].strip() != pr["name"]:
                    err("printer", n, "TARGET_MACHINE %r is not %r" % (raw[21:].strip(), pr["name"]))
                elif raw.startswith(";LAYER:"):
                    layer = int(raw[7:]); in_body = True; layer_z = None
                continue
            code = raw.split(";", 1)[0].strip().upper()
            if not code: continue
            cmd = code.split()[0]
            w = {k: float(v) for k, v in WORD.findall(code[len(cmd):])}
            if cmd in FORBIDDEN: err("forbidden", n, "%s (%s)" % (cmd, FORBIDDEN[cmd])); continue
            if cmd not in KNOWN: warn("unknown", n, "%s is not a command this check knows" % code[:40])
            if cmd == "G20": err("units", n, "inches (G20)")
            elif cmd == "G90": absxyz = True; abse = True
            elif cmd == "G91": absxyz = False; abse = False
            elif cmd == "M82": abse = True
            elif cmd == "M83": abse = False
            elif cmd == "G92":
                for k, v in w.items():
                    if k in pos: pos[k] = v
                if "E" in w: e_peak = w["E"]
            elif cmd == "G28":
                axes = [k for k in "XYZ" if k in code[3:]] or list("XYZ")
                for k in axes: homed[k] = True; pos[k] = 0.0
                if "Z" in axes and max_print_z is not None and max_print_z > 0.5:
                    err("collision", n, "homing Z after printing drives the nozzle into the print")
            elif cmd == "G4":
                advance(w.get("S", 0) + w.get("P", 0) / 1000)
            elif cmd in ("M104", "M109"):
                s = w.get("S", w.get("R"))
                if s is None: continue
                if s < 0: err("temp", n, "negative nozzle temperature %g" % s)
                if s > noz_cap: err("temp", n, "nozzle %g C is above the cap %g C" % (s, noz_cap))
                noz_t = s
                if cmd == "M109": noz = s; t += 30
            elif cmd in ("M140", "M190"):
                s = w.get("S", w.get("R"))
                if s is None: continue
                if s < 0: err("temp", n, "negative bed temperature %g" % s)
                if s > bed_cap: err("temp", n, "bed %g C is above the cap %g C" % (s, bed_cap))
                bed_t = s
                if cmd == "M190": bed = s; t += 60
            elif cmd == "M106":
                s = w.get("S", 255)
                if not 0 <= s <= 255: err("fan", n, "fan speed %g outside 0..255" % s)
            elif cmd in ("G0", "G1"):
                if "F" in w:
                    feed = w["F"]
                new = dict(pos)
                for k in "XYZ":
                    if k in w:
                        if not homed[k]: err("home", n, "%s moves before %s was homed" % (cmd, k))
                        new[k] = w[k] if absxyz else pos[k] + w[k]
                de = 0.0
                if "E" in w:
                    new["E"] = w["E"] if abse else pos["E"] + w["E"]
                    de = new["E"] - pos["E"]
                dist = math.dist((pos["X"], pos["Y"], pos["Z"]), (new["X"], new["Y"], new["Z"]))
                dt = max(dist, abs(de)) / max(feed / 60.0, 0.1)
                advance(dt)
                if feed / 60 > pr["max_speed"] + 1e-6 and dist > 0:
                    warn("speed", n, "%.0f mm/s is faster than the printer's %g mm/s" % (feed / 60, pr["max_speed"]))
                for k, lim in (("X", pr["x"]), ("Y", pr["y"]), ("Z", pr["z"])):
                    if k in w and not (-a.tol <= new[k] <= lim + a.tol):
                        err("bounds", n, "%s=%.2f outside 0..%g" % (k, new[k], lim))
                if max_print_z is not None and "Z" in w and new["Z"] < max_print_z - a.ztol:
                    err("collision", n, "Z %.2f is below the printed height %.2f" % (new["Z"], max_print_z))
                if de != 0:
                    if noz < a.cold:
                        err("cold", n, "extruder moves %.2f mm with the nozzle at about %.0f C (target %g)" % (de, noz, noz_t))
                    xy = math.hypot(new["X"] - pos["X"], new["Y"] - pos["Y"])
                    if de < 0 and -de > a.max_retract:
                        err("retract", n, "retracts %.1f mm (more than %g)" % (-de, a.max_retract))
                    if de > 0 and new["E"] > e_peak + 1e-6:          # new filament (not a prime after a retract)
                        fresh = new["E"] - max(pos["E"], e_peak)
                        if noz < noz_min - 1e-6:
                            err("under-temp", n, "extrudes at about %.0f C, below the material's %g C" % (noz, noz_min))
                        if not extruded_once and bed_t < a.bed_min:
                            warn("bed", n, "first extrusion with the bed at %g C" % bed_t)
                        extruded_once = True
                        ratio = fresh / max(xy, 1e-6)
                        if xy < 1e-6 and fresh > a.max_prime:
                            (err if in_body else warn)("flow", n, "pushes %.1f mm of filament without moving" % fresh)
                        elif xy > 1e-6 and ratio > a.max_flow:
                            (err if in_body else warn)("flow", n, "%.3f mm filament per mm (a %.2f mm^2 line; limit %g)" % (ratio, ratio * fil_area, a.max_flow))
                        if in_body:
                            z = new["Z"]
                            if layer_z is None:
                                layer_z = z
                                if last_layer_z is not None and z < last_layer_z - a.ztol:
                                    err("layer", n, "layer %s at Z %.2f is below the layer before (%.2f)" % (layer, z, last_layer_z))
                                last_layer_z = z if last_layer_z is None else max(last_layer_z, z)
                            max_print_z = z if max_print_z is None else max(max_print_z, z)
                    e_peak = max(e_peak, new["E"])
                pos = new
    if noz_t > 0: warn("end", 0, "nozzle heater still on at the end (%g C)" % noz_t)
    if bed_t > 0: warn("end", 0, "bed heater still on at the end (%g C)" % bed_t)
    if not extruded_once: err("empty", 0, "nothing is printed")
    return errs, warns, counts, t

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--printer", default="anycubic-vyper", choices=sorted(PRINTERS))
    ap.add_argument("--material", default="pla", choices=sorted(MATERIALS))
    ap.add_argument("--nozzle-max", type=float, help="cap for the nozzle, C (default: material and printer)")
    ap.add_argument("--nozzle-min", type=float, help="lowest print temperature, C (default: material)")
    ap.add_argument("--bed-max", type=float)
    ap.add_argument("--bed-min", type=float, default=40, help="warn if the first extrusion has a colder bed")
    ap.add_argument("--cold", type=float, default=170, help="cold-extrusion limit, C (Marlin EXTRUDE_MINTEMP)")
    ap.add_argument("--heat-rate", type=float, default=1.5, help="nozzle/bed heating, C per s (slow = strict)")
    ap.add_argument("--cool-rate", type=float, default=3.0, help="cooling, C per s (fast = strict)")
    ap.add_argument("--filament", type=float, default=1.75, help="filament diameter, mm")
    ap.add_argument("--max-retract", type=float, default=10.0)
    ap.add_argument("--max-prime", type=float, default=12.0, help="new filament in one move without XY, mm")
    ap.add_argument("--max-flow", type=float, default=0.15, help="mm of filament per mm of travel (0.15 = a 0.36 mm^2 line)")
    ap.add_argument("--tol", type=float, default=0.5, help="build volume tolerance, mm")
    ap.add_argument("--ztol", type=float, default=0.01)
    ap.add_argument("--show", type=int, default=5, help="show at most this many of each kind")
    a = ap.parse_args()
    bad = 0
    for f in a.files:
        errs, warns, counts, t = lint(f, a)
        e_n = sum(v for k, v in counts.items() if not k.startswith("warn-"))
        w_n = sum(v for k, v in counts.items() if k.startswith("warn-"))
        print("%s: %s (%d errors, %d warnings; replayed %.1f h)" % (os.path.basename(f), "OK" if not e_n else "ERRORS", e_n, w_n, t / 3600))
        for line in errs + warns: print("  " + line)
        more = {k: v for k, v in counts.items() if v > a.show}
        if more: print("  (more of: %s)" % ", ".join("%s %d" % kv for kv in sorted(more.items())))
        bad += e_n > 0
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
