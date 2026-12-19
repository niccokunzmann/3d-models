# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Calibration prints for each printer and filament, and their results as YAML.

  python3 -I tools/calibration.py cura-args <filament>          slicer settings of a filament (key=value ...)
  python3 -I tools/calibration.py spool <filament>              its default spool id (filament/spools.csv)
  python3 -I tools/calibration.py new <printer> <filament>      empty results file to fill in
  python3 -I tools/calibration.py report <printer> <filament>   what the measurements mean, suggested settings
  python3 -I tools/calibration.py check                         every results file is readable

Files: calibration/printers/<printer>.json (Cura settings), calibration/filaments/<filament>.yaml,
calibration/results/<printer>/<filament>.yaml. The tests are models/<test>/ (TESTS below).
"""
import datetime, glob, json, os, re, subprocess, sys
import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CAL = os.path.join(ROOT, "calibration")
TESTS = ["temperature-tower", "retraction-tower", "overhang-test", "wall-test", "size-test", "fit-test"]


def die(msg):
    sys.stderr.write("calibration: %s\n" % msg); sys.exit(1)


def filament(fid):
    p = os.path.join(CAL, "filaments", fid + ".yaml")
    if not os.path.exists(p):
        die("no filament %s (calibration/filaments/: %s)" % (fid, ", ".join(
            os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(CAL, "filaments", "*.yaml"))))))
    return yaml.safe_load(open(p))


def results_path(printer, fid):
    return os.path.join(CAL, "results", printer, fid + ".yaml")


def model_info(test):
    d = os.path.join(ROOT, "models", test, "export")
    for f in ("report.json", "levels.json"):
        if os.path.exists(os.path.join(d, f)):
            return json.load(open(os.path.join(d, f)))
    die("models/%s has no export/report.json: run make -C models/%s model" % (test, test))


def gcode_name(test, printer, fid):
    r = subprocess.run(["make", "-s", "-C", os.path.join(ROOT, "models", test), "name",
                        "PRINTER=" + printer, "FILAMENT=" + fid], capture_output=True, text=True)
    return r.stdout.strip() or None


def new(printer, fid):
    filament(fid)
    out = results_path(printer, fid)
    if os.path.exists(out):
        die("%s exists already; edit it" % os.path.relpath(out, ROOT))
    g = {t: gcode_name(t, printer, fid) for t in TESTS}
    tt, rt = model_info("temperature-tower"), model_info("retraction-tower")
    ov, wa, si, fi = (model_info(t) for t in ("overhang-test", "wall-test", "size-test", "fit-test"))
    L = ["# Calibration results: printer %s, filament %s (calibration/README.md)." % (printer, fid),
         "# Fill in what you measured; null = not measured yet. Lengths in mm, angles in degrees from",
         "# vertical, temperatures in C. Then: make -C calibration report PRINTER=%s FILAMENT=%s" % (printer, fid),
         "printer: %s" % printer, "filament: %s" % fid, "created: %s" % datetime.date.today(), "",
         "temperature_tower:", "  gcode: %s" % g["temperature-tower"], "  printed: null            # date",
         "  # per level: ok, strings, blobs, rough, weak (layers split), failed, or a few words", "  levels:"]
    L += ["    %d: null" % l["temp_C"] for l in tt["levels"]]
    L += ["  best_C: null", "  notes: null", "",
          "retraction_tower:", "  gcode: %s" % g["retraction-tower"], "  printed: null",
          "  speed_mm_s: %s" % (re.search(r"-(\d+)mms-", g["retraction-tower"] or "") or [None, "null"])[1],
          "  # per level: ok, strings, blobs, thin (line came back late), clicks (extruder), failed", "  levels:"]
    L += ["    %d: null" % l["retraction_mm"] for l in rt["levels"]]
    L += ["  best_mm: null", "  notes: null", "",
          "overhang_test:", "  gcode: %s" % g["overhang-test"], "  printed: null",
          "  # per angle: ok, rough (underside rough), droops (lines hang down), failed"]
    for row in ov["rows"]:
        L += ["  %s:" % {1: "one_line", 2: "two_lines", 3: "three_lines", 4: "four_lines"}.get(row["lines"], "lines_%d" % row["lines"])]
        L += ["    %d: null" % a for a in ov["angles_deg"]]
    L += ["  notes: null", "",
          "wall_test:", "  gcode: %s" % g["wall-test"], "  printed: null",
          "  # thickness at half height: x_leg = the leg that runs along X (measured across it), y_leg = along Y",
          "  walls:"]
    L += ["    - {lines: %d, model_mm: %g, x_leg_mm: null, y_leg_mm: null}" % (w["lines"], w["thickness_mm"]) for w in wa["walls"]]
    L += ["  notes: null", "",
          "size_test:", "  gcode: %s" % g["size-test"], "  printed: null",
          "  # each step: its width in X (arrow) and in Y, and the height of its top above the bed", "  steps:"]
    L += ["    - {model_width_mm: %g, x_mm: null, y_mm: null, model_top_mm: %g, top_mm: null}" % (s["width_mm"], s["top_mm"]) for s in si["steps"]]
    L += ["  notes: null", "",
          "fit_test:", "  gcode: %s" % g["fit-test"], "  printed: null",
          "  reading_mm: null          # wedge pushed in firmly by hand: its scale at the block's front edge",
          "  wedge_back_mm: null       # optional: width of the wedge at its back end, at the top (model %g)" % fi["wedge_back_mm"],
          "  slot_entry_mm: null       # optional: width of the slot at its entry, at the top (model %g)" % fi["slot_entry_mm"],
          "  notes: null", ""]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write("\n".join(L))
    yaml.safe_load(open(out))
    print("wrote", os.path.relpath(out, ROOT))


def fit_line(pairs):
    """least squares y = a x + b; None if fewer than two points"""
    pts = [(x, y) for x, y in pairs if y is not None]
    if len(pts) < 2:
        return None
    n = len(pts); sx = sum(p[0] for p in pts); sy = sum(p[1] for p in pts)
    sxx = sum(p[0] ** 2 for p in pts); sxy = sum(p[0] * p[1] for p in pts)
    a = (n * sxy - sx * sy) / (n * sxx - sx * sx); b = (sy - a * sx) / n
    return a, b


def report(printer, fid):
    p = results_path(printer, fid)
    if not os.path.exists(p):
        die("no results yet: make -C calibration new PRINTER=%s FILAMENT=%s" % (printer, fid))
    r = yaml.safe_load(open(p)) or {}
    fil = filament(fid)
    out, sug = [], {}
    out.append("Calibration: %s with %s" % (printer, fil.get("name", fid)))
    t = r.get("temperature_tower") or {}
    if t.get("best_C"):
        out.append("  temperature: best %s C" % t["best_C"]); sug["material_print_temperature"] = t["best_C"]
    rt = r.get("retraction_tower") or {}
    if rt.get("best_mm"):
        out.append("  retraction: best %s mm at %s mm/s" % (rt["best_mm"], rt.get("speed_mm_s", "?")))
        sug["retraction_amount"] = rt["best_mm"]
    if rt.get("max_mm"):
        out.append("  retraction: at most %s mm (more leaves holes)" % rt["max_mm"])
        sug["max_retraction_mm"] = rt["max_mm"]
    ov = r.get("overhang_test") or {}
    for key in [k for k in ov if k.endswith("line") or k.endswith("lines") or k.startswith("lines_")]:
        ok = [int(a) for a, v in (ov[key] or {}).items() if v and str(v).strip().lower() == "ok"]
        if ok:
            out.append("  overhang (%s): clean up to %d deg from vertical" % (key.replace("_", " "), max(ok)))
            if key == "one_line": sug["support_angle (and the lamp slope limit)"] = max(ok)
    wa = r.get("wall_test") or {}
    for w in wa.get("walls") or []:
        ms = [v for v in (w.get("x_leg_mm"), w.get("y_leg_mm")) if v is not None]
        if ms:
            m = sum(ms) / len(ms)
            out.append("  wall of %d line%s: %.2f mm (model %.2f, %+.2f)" % (w["lines"], "s" if w["lines"] > 1 else "", m, w["model_mm"], m - w["model_mm"]))
    si = r.get("size_test") or {}
    st = si.get("steps") or []
    for ax, key in (("X", "x_mm"), ("Y", "y_mm")):
        f = fit_line([(s["model_width_mm"], s.get(key)) for s in st])
        if f:
            a, b = f
            out.append("  size %s: scale %+.2f %%, outside surfaces %+.3f mm each (measured = %.4f * model %+.3f)" % (ax, (a - 1) * 100, b / 2, a, b))
            sug.setdefault("xy_offset", []).append(round(-b / 2, 3))
    f = fit_line([(s["model_top_mm"], s.get("top_mm")) for s in st])
    if f:
        a, b = f
        out.append("  size Z: scale %+.2f %%, offset %+.3f mm (first layer squash if negative)" % ((a - 1) * 100, b))
    fi = r.get("fit_test") or {}
    if fi.get("reading_mm") is not None:
        g = float(fi["reading_mm"])
        out.append("  fit: parts touch at %+.2f mm model gap (%+.2f per side); for a sliding fit model about %.2f mm gap, for a press fit %.2f" % (g, g / 2, g + 0.2, max(g - 0.05, 0)))
        sug["gap for a sliding fit, mm (both sides)"] = round(g + 0.2, 2)
    if fi.get("wedge_back_mm") is not None:
        out.append("  fit: outside size %+.3f mm (wedge)" % (float(fi["wedge_back_mm"]) - model_info("fit-test")["wedge_back_mm"]))
    if fi.get("slot_entry_mm") is not None:
        out.append("  fit: inside size %+.3f mm (slot)" % (float(fi["slot_entry_mm"]) - model_info("fit-test")["slot_entry_mm"]))
    if "xy_offset" in sug:
        sug["xy_offset"] = round(sum(sug["xy_offset"]) / len(sug["xy_offset"]), 3)
    if len(out) == 1:
        out.append("  nothing measured yet: fill in %s" % os.path.relpath(p, ROOT))
    if sug:
        out += ["", "Suggested settings (put the slicer ones into calibration/filaments/%s.yaml, cura:)" % fid]
        out += ["  %s: %s" % kv for kv in sug.items()]
    print("\n".join(out))


def check():
    n = 0
    for p in sorted(glob.glob(os.path.join(CAL, "results", "*", "*.yaml"))) + sorted(glob.glob(os.path.join(CAL, "filaments", "*.yaml"))):
        try:
            d = yaml.safe_load(open(p))
        except yaml.YAMLError as e:
            die("%s: %s" % (os.path.relpath(p, ROOT), e))
        if not isinstance(d, dict):
            die("%s: not a mapping" % os.path.relpath(p, ROOT))
        n += 1
    print("calibration: %d files OK" % n)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        die(__doc__)
    if a[0] == "cura-args":
        print(" ".join("%s=%s" % (k, v) for k, v in (filament(a[1]).get("cura") or {}).items()))
    elif a[0] == "spool":
        print(filament(a[1]).get("spool", ""))
    elif a[0] == "new":
        new(a[1], a[2])
    elif a[0] == "report":
        report(a[1], a[2])
    elif a[0] == "check":
        check()
    else:
        die(__doc__)
