# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
"""Filament log: what each print used, and what is left on each spool (roll).

  python3 tools/filament.py log MODEL VERSION GCODE SPOOL [--date YYYY-MM-DD] [--note TEXT]
  python3 tools/filament.py report

filament/spools.csv  one line per spool: id, material, colour, diameter, density, net weight, price, link
filament/prints.csv  one line per print: date, model, version, G-code, spool, metres, grams, note
Grams come from the "Filament used" length in the G-code header (Cura), the spool's filament
diameter and density. Cost = grams x spool price / spool weight (if the price is known)."""
import csv, datetime, math, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SPOOLS, PRINTS = os.path.join(ROOT, "filament", "spools.csv"), os.path.join(ROOT, "filament", "prints.csv")
PRINT_FIELDS = ["date", "model", "version", "gcode", "spool", "metres", "grams", "note"]

def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

def spool_by_id():
    return {s["id"]: s for s in read(SPOOLS)}

def grams(metres, spool):
    d = float(spool["diameter_mm"]) / 10                      # cm
    return metres * 100 * math.pi * (d / 2) ** 2 * float(spool["density_g_cm3"])

def gcode_metres(path):
    with open(path, errors="replace") as f:
        for _, line in zip(range(200), f):
            m = re.match(r";Filament used: *([0-9.]+) *m", line)
            if m:
                return float(m.group(1))
    sys.exit("no ';Filament used: ...m' line in the G-code header of " + path)

def money(x, cur):
    return "%.2f %s" % (x, cur) if x is not None else "?"

def log(model, version, gcode, spool_id, date=None, note=""):
    spools = spool_by_id()
    if spool_id not in spools:
        sys.exit("unknown spool %r; spools: %s (add it to filament/spools.csv)" % (spool_id, ", ".join(spools)))
    m = gcode_metres(gcode)
    row = {"date": date or datetime.date.today().isoformat(), "model": model, "version": str(version),
           "gcode": os.path.basename(gcode), "spool": spool_id, "metres": "%.2f" % m,
           "grams": "%.1f" % grams(m, spools[spool_id]), "note": note}
    new = not os.path.exists(PRINTS)
    with open(PRINTS, "a", newline="") as f:
        w = csv.DictWriter(f, PRINT_FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)
    print("logged:", row["date"], model, "v" + row["version"], row["metres"], "m =", row["grams"], "g on", spool_id)

def cost(g, s):
    try:
        return g * float(s["price"]) / float(s["net_weight_g"])
    except (ValueError, KeyError):
        return None

def report():
    spools, prints = spool_by_id(), read(PRINTS) if os.path.exists(PRINTS) else []
    print("Prints")
    for p in prints:
        s = spools[p["spool"]]
        print("  %s  %-22s v%-3s %7s m %7s g  %10s  %s" % (p["date"], p["model"], p["version"], p["metres"], p["grams"],
              money(cost(float(p["grams"]), s), s["currency"]), p["note"]))
    print("\nPer model (all versions, all prints)")
    tot = {}
    for p in prints:
        t = tot.setdefault(p["model"], [0, 0.0, 0.0, None, spools[p["spool"]]["currency"]])
        t[0] += 1; t[1] += float(p["metres"]); t[2] += float(p["grams"])
        c = cost(float(p["grams"]), spools[p["spool"]])
        t[3] = None if c is None or (t[0] > 1 and t[3] is None) else (t[3] or 0) + c
    for k, (n, m, g, c, cur) in tot.items():
        print("  %-26s %d prints %8.2f m %8.1f g  %s" % (k, n, m, g, money(c, cur) if c is not None else "cost ?"))
    print("\nSpools")
    for sid, s in spools.items():
        used = sum(float(p["grams"]) for p in prints if p["spool"] == sid)
        net = float(s["net_weight_g"])
        per_g = cost(1.0, s)
        print("  %-30s %s %s, %s g: used %.1f g, left %.0f g (%.0f %%), %s per kg" % (
            sid, s["material"], s["colour"], s["net_weight_g"], used, net - used, 100 * (net - used) / net,
            money(per_g * 1000, s["currency"]) if per_g is not None else "price ?"))

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["report"]:
        report()
    elif a[:1] == ["log"] and len(a) >= 5:
        opt = dict(zip(a[5::2], a[6::2]))
        log(a[1], a[2], a[3], a[4], opt.get("--date"), opt.get("--note", ""))
    else:
        sys.exit(__doc__)
