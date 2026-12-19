# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""G-code lint: replay a print job on a model of the printer and report anything that a mistake
(by a person, a slicer or an AI agent) could have put in it. Marlin flavour, as Cura writes it.

    python3 tools/gcode-lint.py file.gcode [more.gcode ...] [--settings print/<printer>.json] [key=value ...]

Exit code 1 if any ERROR. The printer model tracks: absolute/relative moves (G90/G91, M82/M83, G92),
homing (G28), position, nozzle and bed temperature over time (M104/M109/M140/M190, heating and
cooling at a limited rate), fan, feed rates, every layer printed so far and where it put filament.

ERRORs about the machine
  units      inches (G20), or the print is tiny (a model in metres instead of mm)
  home       a move on an axis that was never homed
  bounds     the head leaves the build volume while printing (after the print only a warning: the
             printer's end switches stop it)
  collision  the nozzle goes lower than something already printed
  temp       nozzle or bed set above the cap (printer or material), or a negative temperature
  cold       the extruder moves while the nozzle is below the cold-extrusion limit (170 C)
  under-temp extruding below the material's lowest print temperature
  forbidden  commands that change the printer itself or switch safety off (M302, M500, M502, ...)
  printer    the file is for another printer (file name / TARGET_MACHINE)
ERRORs about the print
  first-layer the first layer is not on the bed (too high: prints in the air; below 0.05 mm: the
             nozzle scrapes the bed)
  layer      a layer is not higher than the one before, a layer is thicker than 3/4 of the nozzle,
             or there is a gap (a layer missing)
  air        filament laid where the layer below has nothing: a piece with nothing holding it (a
             floating part), or reaching more than --air-max mm from where it is held (an overhang the
             slicer should have supported, a layer shifted sideways). A wall may reach --air-max mm,
             a bridge or solid surface --bridge-max mm (beyond --air-max it is a warning: it may sag).
  width      the typical line is far too thin or too wide for the nozzle, or (with --settings) for
             the line width (wrong filament diameter, wrong flow, E scaled by a post-processing script)
  flow       far too much filament for the length of a move (a blob), or filament pushed while not
             moving inside the print
  retract    a retraction longer than --max-retract mm
  truncated  the file stops early (fewer layers than its header says, or no end code)
  header     the filament the file really uses differs from what its header says (a post-processing
             step changed the extrusion)
  settings   (with --settings) the file does not match the agreed slicer settings: first layer and
             layer height, nozzle and bed temperatures, retraction length, filament diameter, fan
WARNings
  unknown commands, bed not heated before the first extrusion, very fast moves, high volumetric
  flow, heaters on at the end, moves outside the build volume after the print, fat purge lines in
  the start code, no part-cooling fan for PLA.
"""
import argparse, collections, json, math, os, re, sys

PRINTERS = {   # build volume from the Cura machine definition; limits from the printer's firmware
    "anycubic-vyper": dict(name="Anycubic Vyper", x=250.0, y=255.0, z=265.0, nozzle=0.4, nozzle_max=260,
                           bed_max=110, max_speed=300.0, max_volumetric=15.0),
}
MATERIALS = {  # print window of the filament
    "pla": dict(nozzle_min=180, nozzle_max=230, bed_max=80, fan=True),
}
FORBIDDEN = {"M302": "allows cold extrusion", "M500": "writes settings to EEPROM", "M502": "factory reset",
             "M92": "changes steps per mm", "M211": "switches software endstops", "M851": "changes probe offset",
             "M206": "changes home offset", "M303": "PID autotune", "M999": "restart after error",
             "M120": "enables endstops", "M121": "disables endstops", "M907": "motor current",
             "M112": "emergency stop"}
KNOWN = {"G0", "G1", "G4", "G20", "G21", "G28", "G90", "G91", "G92", "M82", "M83", "M84", "M104", "M105", "M106",
         "M107", "M109", "M117", "M118", "M140", "M190", "M300", "M400", "M18", "M73", "M204", "M205",
         "M201", "M203", "M220", "M221", "M486"}
WORD = re.compile(r"([A-Z])([-+]?[0-9]*\.?[0-9]+)")
CELL = 0.5     # mm, grid for "is there filament below"

def load_settings(path, over):
    """The slicer settings as CuraEngine used them: extruder values win over global, key=value over both."""
    if not path: return None
    cfg = json.load(open(path))
    s = dict(cfg.get("global", {})); s.update(cfg.get("extruders", {}).get("0", {})); s.update(over)
    return s

def lint(path, a):
    pr, mat = PRINTERS[a.printer], MATERIALS[a.material]
    noz_cap = min(pr["nozzle_max"], a.nozzle_max or mat["nozzle_max"])
    bed_cap = min(pr["bed_max"], a.bed_max or mat["bed_max"])
    noz_min = a.nozzle_min or mat["nozzle_min"]
    nozzle = pr["nozzle"]
    S = load_settings(a.settings, a.over)
    def sf(k):
        try: return float(S[k])
        except (KeyError, TypeError, ValueError): return None
    errs, warns, counts = [], [], {}
    def report(kind, lst, n, msg):
        counts[kind] = counts.get(kind, 0) + 1
        if counts[kind] <= a.show: lst.append("%s:%d: %s %s" % (os.path.basename(path), n, kind, msg))
    def err(kind, n, msg): report(kind, errs, n, msg)
    def warn(kind, n, msg): report("warn-" + kind, warns, n, msg)

    base = os.path.basename(path)
    if not base.endswith("-" + a.printer + ".gcode"):
        err("printer", 0, "file name does not end with -%s.gcode" % a.printer)
    if S is not None:
        d = sf("material_diameter")
        if d is not None and abs(d - a.filament) > 0.05:
            err("settings", 0, "the slicer used %g mm filament, the printer has %g mm" % (d, a.filament))
    absxyz, abse = True, True
    pos = {"X": 0.0, "Y": 0.0, "Z": 0.0, "E": 0.0}
    homed = {"X": False, "Y": False, "Z": False}
    noz_t = bed_t = 0.0          # targets
    noz = bed = 20.0             # modelled actual temperatures
    t = 0.0; feed = 1500.0       # time (s) and feed rate (mm/min)
    max_print_z = None; layer = None; layer_z = None; last_layer_z = None; layer_h = None
    in_body = False; end_phase = False; extruded_once = False; e_peak = 0.0
    fil_area = math.pi * (a.filament / 2) ** 2
    hdr = {}; layer_count = 0; steps = []; first_layer_z = None
    widths = collections.Counter(); vol_max = 0.0; vol_line = 0
    fan_on_body = False; body_fresh = 0.0
    bx = [1e9, -1e9]; by = [1e9, -1e9]
    prev_cells, cur_cells, sup_cells, unsup = set(), set(), set(), {}   # grid cells of the layer below / this layer
    layer_line = 0; typ = None; typ_at = {}; layer_moves_e = layer_fresh = False
    retracts = collections.Counter(); first_retract = None; tower_retract = tower_temp = False
    def advance(dt):
        nonlocal noz, bed, t
        t += dt
        for name in ("noz", "bed"):
            cur, tgt = (noz, noz_t) if name == "noz" else (bed, bed_t)
            if tgt > cur: cur = min(tgt, cur + a.heat_rate * dt)      # slow heating (pessimistic for "is it hot")
            else: cur = max(tgt, cur - a.cool_rate * dt)              # fast cooling (pessimistic too)
            if name == "noz": noz = cur
            else: bed = cur
    def supported(x, y):
        cx, cy = int(x / CELL), int(y / CELL)
        if (cx, cy) in prev_cells: return True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (cx + dx, cy + dy) in prev_cells: return True
        return False
    NB = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]
    def finish_layer():
        """Filament over nothing in this layer: pieces with no anchor float; anchored pieces may reach
        --air-max mm from the anchor (a bridge over a small hole, a short overhang)."""
        u = {c: v for c, v in unsup.items() if c not in sup_cells}
        if not u or a.no_air: return
        dist, front = {}, []
        for c in u:
            if any((c[0] + dx, c[1] + dy) in sup_cells for dx, dy in NB): dist[c] = 1; front.append(c)
        while front:
            nxt = []
            for c in front:
                for dx, dy in NB:
                    d = (c[0] + dx, c[1] + dy)
                    if d in u and d not in dist: dist[d] = dist[c] + 1; nxt.append(d)
            front = nxt
        floating = [c for c in u if c not in dist]
        if len(floating) > 2:
            c = floating[0]
            err("air", u[c][0], "layer %s: %.0f mm of line with nothing below and nothing holding it, near X%.1f Y%.1f (a floating part?)" % (
                layer, len(floating) * CELL, c[0] * CELL, c[1] * CELL))
        walls = [c for c in dist if u[c][1]]
        if walls:
            c = max(walls, key=dist.get)
            if dist[c] * CELL > a.air_max:
                err("air", u[c][0], "layer %s: a wall reaches %.1f mm out over nothing near X%.1f Y%.1f (a shifted layer, or an overhang that needs support?)" % (
                    layer, dist[c] * CELL, c[0] * CELL, c[1] * CELL))
        rest = [c for c in dist if not u[c][1]]
        if rest:
            c = max(rest, key=dist.get)
            if dist[c] * CELL > a.bridge_max:
                err("air", u[c][0], "layer %s: a bridge reaches %.1f mm out over nothing near X%.1f Y%.1f (too long to print)" % (
                    layer, dist[c] * CELL, c[0] * CELL, c[1] * CELL))
            elif dist[c] * CELL > a.air_max:
                warn("bridge", u[c][0], "layer %s: %s printed over a hollow, up to %.1f mm from where it is held (it may sag; infill below would carry it)" % (
                    layer, typ_at.get(c, "a surface"), dist[c] * CELL))
    with open(path, errors="replace") as fh:
        for n, raw in enumerate(fh, 1):
            if raw.startswith(";"):
                if raw.startswith(";TARGET_MACHINE.NAME:") and raw[21:].strip() != pr["name"]:
                    err("printer", n, "TARGET_MACHINE %r is not %r" % (raw[21:].strip(), pr["name"]))
                elif raw.startswith(";LAYER:"):
                    if layer is not None: finish_layer()
                    if cur_cells or layer is None:
                        prev_cells, cur_cells = cur_cells, set()
                    sup_cells, unsup, typ_at = set(), {}, {}
                    if layer is not None and layer_moves_e and not layer_fresh:
                        err("layer", layer_line, "layer %s lays no new filament (printed twice, or E went backwards)" % layer)
                    try: layer = int(raw[7:])
                    except ValueError:
                        err("layer", n, "bad layer line %r" % raw.strip()[:30]); layer = (layer or 0) + 1
                    in_body = True; layer_z = None; layer_count += 1; layer_line = n
                    layer_moves_e = layer_fresh = False
                elif raw.startswith(";LAYER_COUNT:"):
                    try: hdr["layers"] = int(raw[13:])
                    except ValueError: err("truncated", n, "bad layer count line")
                elif raw.startswith(";TYPE:"): typ = raw[6:].strip()
                elif raw.startswith(";Filament used:"):
                    m = re.match(r"\s*([0-9.]+)m", raw[15:])
                    if m: hdr["filament_m"] = float(m.group(1))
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
                if s == 0 and in_body: end_phase = True
                if "temperature tower" in raw.lower(): tower_temp = True
                elif S is not None and s > 0 and not end_phase:
                    ks = ["material_print_temperature_layer_0"] if not in_body else (
                         ["material_print_temperature_layer_0", "material_print_temperature"] if layer == 0 else ["material_print_temperature"])
                    exps = [sf(k) for k in ks if sf(k) is not None]
                    if exps and all(abs(s - v) > 0.5 for v in exps):
                        err("settings", n, "nozzle %g C, the settings say %s C (%s)" % (s, "/".join("%g" % v for v in exps), ks[-1]))
                noz_t = s
                if cmd == "M109": noz = s; t += 30
            elif cmd in ("M140", "M190"):
                s = w.get("S", w.get("R"))
                if s is None: continue
                if s < 0: err("temp", n, "negative bed temperature %g" % s)
                if s > bed_cap: err("temp", n, "bed %g C is above the cap %g C" % (s, bed_cap))
                if S is not None and s > 0:
                    exps = [v for v in (sf("material_bed_temperature_layer_0"), sf("material_bed_temperature")) if v is not None]
                    if exps and all(abs(s - v) > 0.5 for v in exps):
                        err("settings", n, "bed %g C, the settings say %s C" % (s, "/".join("%g" % v for v in exps)))
                bed_t = s
                if cmd == "M190": bed = s; t += 60
            elif cmd == "M106":
                s = w.get("S", 255)
                if not 0 <= s <= 255: err("fan", n, "fan speed %g outside 0..255" % s)
                if s > 0 and in_body and not end_phase: fan_on_body = True
            elif cmd == "M117" and "RETRACT" in code: tower_retract = True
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
                        if end_phase: warn("end-bounds", n, "after the print: %s=%.2f outside 0..%g (the end switches stop it)" % (k, new[k], lim))
                        else: err("bounds", n, "%s=%.2f outside 0..%g" % (k, new[k], lim))
                if max_print_z is not None and "Z" in w and new["Z"] < max_print_z - a.ztol:
                    err("collision", n, "Z %.2f is below the printed height %.2f" % (new["Z"], max_print_z))
                xy = math.hypot(new["X"] - pos["X"], new["Y"] - pos["Y"])
                if de != 0:
                    if in_body and not end_phase: layer_moves_e = True
                    if noz < a.cold:
                        err("cold", n, "extruder moves %.2f mm with the nozzle at about %.0f C (target %g)" % (de, noz, noz_t))
                    if de < 0 and -de > a.max_retract + 1e-3:
                        err("retract", n, "retracts %.1f mm (more than %g)" % (-de, a.max_retract))
                    if de < 0 and xy < 1e-6 and in_body and not end_phase:
                        r = round(-de, 2); retracts[r] += 1
                        if first_retract is None: first_retract = (n, r)
                    if de > 0 and new["E"] > e_peak + 1e-6:          # new filament (not a prime after a retract)
                        fresh = new["E"] - max(pos["E"], e_peak)
                        if noz < noz_min - 1e-6:
                            err("under-temp", n, "extrudes at about %.0f C, below the material's %g C" % (noz, noz_min))
                        if not extruded_once and bed_t < a.bed_min:
                            warn("bed", n, "first extrusion with the bed at %g C" % bed_t)
                        extruded_once = True
                        ratio = fresh / max(xy, 1e-6)
                        body = in_body and not end_phase
                        if xy < 1e-6 and fresh > (a.max_prime_body if body else a.max_prime):
                            (err if body else warn)("flow", n, "pushes %.1f mm of filament without moving" % fresh)
                        elif xy > 1e-6 and ratio > a.max_flow:
                            (err if body else warn)("flow", n, "%.3f mm filament per mm (a %.2f mm^2 line; limit %g)" % (ratio, ratio * fil_area, a.max_flow))
                        if body:
                            body_fresh += fresh; layer_fresh = True
                            z = new["Z"]
                            if layer_z is None:                          # first extrusion of this layer
                                layer_z = z
                                if last_layer_z is None:
                                    first_layer_z = z; layer_h = z
                                    if z < a.min_first: err("first-layer", n, "first layer at Z %.2f: the nozzle scrapes the bed" % z)
                                    if z > a.max_first_factor * nozzle: err("first-layer", n, "first layer at Z %.2f: printed in the air" % z)
                                else:
                                    step = z - last_layer_z
                                    layer_h = step
                                    if step < a.ztol: err("layer", n, "layer %s at Z %.2f is not above the layer before (%.2f)" % (layer, z, last_layer_z))
                                    elif step > 0.75 * nozzle + 1e-6: err("layer", n, "layer %s is %.2f mm thick (more than 3/4 of the %.1f mm nozzle)" % (layer, step, nozzle))
                                    else: steps.append((n, layer, step))
                                last_layer_z = z if last_layer_z is None else max(last_layer_z, z)
                            max_print_z = z if max_print_z is None else max(max_print_z, z)
                            for xx, yy in ((pos["X"], pos["Y"]), (new["X"], new["Y"])):
                                bx[0] = min(bx[0], xx); bx[1] = max(bx[1], xx); by[0] = min(by[0], yy); by[1] = max(by[1], yy)
                            if xy > 1e-6:
                                if xy >= 1.0 and layer_h and layer_h > 0:
                                    widths[round(fresh * fil_area / (xy * layer_h), 2)] += xy
                                v = fresh * fil_area / max(dt, 1e-6)
                                if v > vol_max: vol_max, vol_line = v, n
                                k = max(1, int(xy / CELL))
                                for i in range(k + 1):
                                    px = pos["X"] + (new["X"] - pos["X"]) * i / k
                                    py = pos["Y"] + (new["Y"] - pos["Y"]) * i / k
                                    c = (int(px / CELL), int(py / CELL))
                                    cur_cells.add(c)
                                    if layer == 0 or supported(px, py): sup_cells.add(c)
                                    else:
                                        wall = bool(typ) and typ.startswith("WALL")
                                        if c not in unsup: unsup[c] = [n, wall]; typ_at[c] = (typ or "").lower()
                                        elif wall: unsup[c][1] = True
                    e_peak = max(e_peak, new["E"])
                pos = new
    # after the whole file
    if layer is not None: finish_layer()
    if layer is not None and layer_moves_e and not layer_fresh and not end_phase:
        err("layer", layer_line, "layer %s lays no new filament" % layer)
    if noz_t > 0 or bed_t > 0:
        (err if in_body else warn)("truncated", 0, "the file ends with heaters on (nozzle %g C, bed %g C): cut off, or no end code" % (noz_t, bed_t))
    if not extruded_once: err("empty", 0, "nothing is printed")
    if "layers" in hdr and hdr["layers"] != layer_count:
        err("truncated", 0, "%d layers in the file, the header says %d" % (layer_count, hdr["layers"]))
    if "filament_m" in hdr and body_fresh > 0:
        m = body_fresh / 1000
        if abs(m - hdr["filament_m"]) > 0.02 * hdr["filament_m"] + 0.01:
            err("header", 0, "the file extrudes %.2f m, its header says %.2f m" % (m, hdr["filament_m"]))
    if bx[1] > bx[0] or by[1] > by[0]:
        size = max(bx[1] - bx[0], by[1] - by[0])
        if size < a.min_size: err("units", 0, "the print is only %.2f mm big: a model in metres or cm?" % size)
    if steps:
        typical = sorted(s for _, _, s in steps)[len(steps) // 2]
        for n, l, s in steps:
            if s > 1.5 * typical + a.ztol:
                err("layer", n, "layer %s is %.2f mm above the one before, layers are %.2f: a layer missing?" % (l, s, typical))
        if S is not None and sf("layer_height") is not None and abs(typical - sf("layer_height")) > 0.005:
            err("settings", 0, "layers are %.3f mm, the settings say %g" % (typical, sf("layer_height")))
    if S is not None and first_layer_z is not None and sf("layer_height_0") is not None and abs(first_layer_z - sf("layer_height_0")) > 0.02:
        err("settings", 0, "first layer at %.2f mm, the settings say %g" % (first_layer_z, sf("layer_height_0")))
    if widths:
        tot = sum(widths.values()); acc = 0.0
        for wv in sorted(widths):
            acc += widths[wv]
            if acc >= tot / 2: break
        if not (a.min_width * nozzle <= wv <= a.max_width * nozzle):
            err("width", 0, "typical line %.2f mm wide for a %.1f mm nozzle (wrong filament diameter or flow?)" % (wv, nozzle))
        elif S is not None and sf("line_width"):
            lw = sf("line_width")
            if not (0.7 * lw <= wv <= 1.4 * lw):
                err("width", 0, "typical line %.2f mm wide, the settings say %g mm (flow or filament diameter wrong?)" % (wv, lw))
    if vol_max > pr["max_volumetric"]:
        warn("volumetric", vol_line, "%.1f mm^3/s, more than the hot end melts (about %g)" % (vol_max, pr["max_volumetric"]))
    if mat["fan"] and in_body and not fan_on_body and (S is None or str(S.get("cool_fan_enabled", "True")) == "True"):
        warn("fan", 0, "the part-cooling fan never runs during the print")
    if S is not None and retracts and str(S.get("retraction_enable", "True")) == "True":
        exp = sf("retraction_amount")
        if exp is not None:
            if tower_retract: got, where = first_retract[1], first_retract[0]
            else: got, where = retracts.most_common(1)[0][0], 0
            if abs(got - exp) > 0.05:
                err("settings", where, "retracts %.2f mm, the settings say %g" % (got, exp))
    return errs, warns, counts, t

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="G-code files, and key=value settings that override --settings")
    ap.add_argument("--printer", default="anycubic-vyper", choices=sorted(PRINTERS))
    ap.add_argument("--material", default="pla", choices=sorted(MATERIALS))
    ap.add_argument("--settings", help="the slicer settings json (print/<printer>.json) the file must match")
    ap.add_argument("--nozzle-max", type=float, help="cap for the nozzle, C (default: material and printer)")
    ap.add_argument("--nozzle-min", type=float, help="lowest print temperature, C (default: material)")
    ap.add_argument("--bed-max", type=float)
    ap.add_argument("--bed-min", type=float, default=40, help="warn if the first extrusion has a colder bed")
    ap.add_argument("--cold", type=float, default=170, help="cold-extrusion limit, C (Marlin EXTRUDE_MINTEMP)")
    ap.add_argument("--heat-rate", type=float, default=1.5, help="nozzle/bed heating, C per s (slow = strict)")
    ap.add_argument("--cool-rate", type=float, default=3.0, help="cooling, C per s (fast = strict)")
    ap.add_argument("--filament", type=float, default=1.75, help="filament diameter, mm")
    ap.add_argument("--max-retract", type=float, default=10.0)
    ap.add_argument("--max-prime", type=float, default=12.0, help="new filament in one move without XY in the start code, mm")
    ap.add_argument("--max-prime-body", type=float, default=1.0, help="the same inside the print, mm")
    ap.add_argument("--max-flow", type=float, default=0.15, help="mm of filament per mm of travel (0.15 = a 0.36 mm^2 line)")
    ap.add_argument("--min-width", type=float, default=0.5, help="typical line at least this times the nozzle")
    ap.add_argument("--max-width", type=float, default=2.5, help="typical line at most this times the nozzle")
    ap.add_argument("--min-first", type=float, default=0.05, help="lowest first layer, mm")
    ap.add_argument("--max-first-factor", type=float, default=1.5, help="highest first layer, times the nozzle")
    ap.add_argument("--min-size", type=float, default=3.0, help="a print smaller than this (mm) is a unit mistake")
    ap.add_argument("--air-max", type=float, default=5.0, help="farthest a line may reach over nothing from where it is held, mm")
    ap.add_argument("--bridge-max", type=float, default=25.0, help="the same for bridges and solid surfaces, mm")
    ap.add_argument("--no-air", action="store_true", help="skip the check for lines over nothing")
    ap.add_argument("--tol", type=float, default=0.5, help="build volume tolerance, mm")
    ap.add_argument("--ztol", type=float, default=0.01)
    ap.add_argument("--show", type=int, default=5, help="show at most this many of each kind")
    a = ap.parse_args()
    a.over = dict(f.split("=", 1) for f in a.files if "=" in f)
    files = [f for f in a.files if "=" not in f]
    bad = 0
    for f in files:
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
