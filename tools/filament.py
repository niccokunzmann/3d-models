# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Print log: filament and electricity of each print, and what is left on each spool (roll).

  python3 tools/filament.py log MODEL VERSION GCODE SPOOL PRINTER [--percent P] [--date YYYY-MM-DD] [--note TEXT]
  python3 tools/filament.py report

filament/spools.csv       one line per roll: id, material, colour, diameter, density, net weight, price
filament/printers.csv     one line per printer: id, name, average power while printing (W)
filament/electricity.csv  electricity price per kWh from a date on (the newest line before a print counts)
filament/prints.csv       one line per print: date, model, version, G-code, spool, printer, percent,
                          metres, grams, hours, kWh, note
Metres and hours come from the G-code (extrusion and Cura's ;TIME_ELAPSED). A print stopped early is
logged with --percent: the percent the printer showed, taken as a share of the layers. Grams use the
spool's diameter and density, kWh the printer's average power. Costs are worked out in the report."""
import csv, datetime, math, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "filament")
F = {k: os.path.join(ROOT, k + ".csv") for k in ("spools", "printers", "electricity", "prints")}
PRINT_FIELDS = ["date", "model", "version", "gcode", "spool", "printer", "percent",
                "metres", "grams", "hours", "kwh", "note"]

def read(name):
    with open(F[name], newline="") as f:
        return list(csv.DictReader(f))

def by_id(name):
    return {r["id"]: r for r in read(name)}

def grams(metres, spool):
    d = float(spool["diameter_mm"]) / 10                      # cm
    return metres * 100 * math.pi * (d / 2) ** 2 * float(spool["density_g_cm3"])

def gcode_progress(path, percent=100.0):
    """Filament (m) and time (h) up to the layer at percent of the layer count."""
    layers = []                                                # (filament mm, seconds) at each layer start
    e = hw = cur = t = 0.0
    rel = False
    with open(path, errors="replace") as fh:
        for line in fh:
            if line.startswith(";LAYER:"):
                layers.append((e, t))
            elif line.startswith(";TIME_ELAPSED:"):
                t = float(line.split(":")[1])
            elif line.startswith("M83"):
                rel = True
            elif line.startswith("M82"):
                rel = False
            elif line.startswith("G92"):
                m = re.search(r"E([-0-9.]+)", line)
                if m:
                    hw = cur = float(m.group(1))
            elif line.startswith(("G1 ", "G0 ")) and "E" in line:
                m = re.search(r"E([-0-9.]+)", line)
                if m:
                    v = float(m.group(1))
                    cur = cur + v if rel else v
                    if cur > hw:                               # count only new filament, not un-retracts
                        e += cur - hw; hw = cur
    if not layers:
        sys.exit("no ;LAYER: lines in " + path + " (not a Cura G-code?)")
    if percent >= 100:
        return e / 1000, t / 3600
    em, ts = layers[min(len(layers) - 1, int(len(layers) * percent / 100))]
    return em / 1000, ts / 3600

def rate_on(date):
    rows = sorted(read("electricity"), key=lambda r: r["from"])
    ok = [r for r in rows if r["from"] <= date]
    return (ok or rows)[-1]

def log(model, version, gcode, spool_id, printer_id, percent=100.0, date=None, note=""):
    spools, printers = by_id("spools"), by_id("printers")
    for key, table, name in ((spool_id, spools, "spools"), (printer_id, printers, "printers")):
        if key not in table:
            sys.exit("unknown id %r; known: %s (add it to filament/%s.csv)" % (key, ", ".join(table), name))
    m, h = gcode_progress(gcode, percent)
    row = {"date": date or datetime.date.today().isoformat(), "model": model, "version": str(version),
           "gcode": os.path.basename(gcode), "spool": spool_id, "printer": printer_id, "percent": "%g" % percent,
           "metres": "%.2f" % m, "grams": "%.1f" % grams(m, spools[spool_id]), "hours": "%.2f" % h,
           "kwh": "%.2f" % (h * float(printers[printer_id]["avg_watts"]) / 1000), "note": note}
    new = not os.path.exists(F["prints"])
    with open(F["prints"], "a", newline="") as f:
        w = csv.DictWriter(f, PRINT_FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)
    print("logged: %(date)s %(model)s v%(version)s %(percent)s %%: %(metres)s m = %(grams)s g, %(hours)s h = %(kwh)s kWh" % row)

def filament_cost(g, s):
    try:
        return g * float(s["price"]) / float(s["net_weight_g"]), s["currency"]
    except (ValueError, KeyError):
        return None, s.get("currency", "")

def report():
    spools = by_id("spools")
    prints = read("prints") if os.path.exists(F["prints"]) else []
    tot = {}
    print("Prints                                       filament            electricity          total")
    for p in prints:
        fc, cur = filament_cost(float(p["grams"]), spools[p["spool"]])
        r = rate_on(p["date"])
        ec = float(p["kwh"]) * float(r["price_per_kwh"])
        allc = None if fc is None else fc + ec
        print("  %s %-18s v%-2s %4s%% %6s m %6s g %5s %6s h %5s kWh %5.2f  %s %s" % (
            p["date"], p["model"], p["version"], p["percent"], p["metres"], p["grams"],
            "%.2f" % fc if fc is not None else "?", p["hours"], p["kwh"], ec,
            "%.2f %s" % (allc, cur) if allc is not None else "?", p["note"]))
        t = tot.setdefault(p["model"], [0, 0.0, 0.0, 0.0, 0.0, 0.0, cur])
        t[0] += 1; t[1] += float(p["grams"]); t[2] += float(p["hours"]); t[3] += float(p["kwh"])
        t[4] += fc or 0; t[5] += ec
    print("\nPer model (all versions, all prints)")
    for k, (n, g, h, kwh, fc, ec, cur) in tot.items():
        print("  %-24s %d prints %7.1f g %6.1f h %5.2f kWh  filament %.2f + electricity %.2f = %.2f %s" % (
            k, n, g, h, kwh, fc, ec, fc + ec, cur))
    print("\nSpools")
    for sid, s in spools.items():
        used = sum(float(p["grams"]) for p in prints if p["spool"] == sid)
        net = float(s["net_weight_g"])
        pk, cur = filament_cost(1000.0, s)
        print("  %-30s %s %s: used %.1f g, left %.0f g of %.0f g (%.0f %%), %s per kg" % (
            sid, s["material"], s["colour"], used, net - used, net, 100 * (net - used) / net,
            "%.2f %s" % (pk, cur) if pk is not None else "price ?"))
    r = rate_on(datetime.date.today().isoformat())
    print("\nElectricity now: %s %s per kWh (from %s, %s)" % (r["price_per_kwh"], r["currency"], r["from"], r["source"]))

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["report"]:
        report()
    elif a[:1] == ["log"] and len(a) >= 6:
        opt = dict(zip(a[6::2], a[7::2]))
        log(a[1], a[2], a[3], a[4], a[5], float(opt.get("--percent", 100)), opt.get("--date"), opt.get("--note", ""))
    else:
        sys.exit(__doc__)
