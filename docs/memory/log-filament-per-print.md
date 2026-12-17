---
name: log-filament-per-print
description: "Every print is logged with filament, time and electricity (filament/prints.csv via make printed); make filament shows costs and what is left per spool"
metadata:
  type: feedback
  modified: 2026-12-17T19:20:43.719Z
---

For every model print, record how much filament and electricity it used, so the user can compute costs and see how much is left on each spool (roll). The log is in the repo under `filament/`: prints.csv (one line per print), spools.csv (rolls: weight, price; Geeetech Black Walnut 1 kg = 12 GBP), printers.csv (average watts; Vyper 100 W is an estimate until measured), electricity.csv (price per kWh by date; UK Ofgem cap values, the user may give their tariff). Ivy lamp shade v1 and v2 were each logged as printed once on 2026-12-17.

The printer's percent display is (per the user) based on layer count, so a stopped print is logged with PERCENT=<shown> as a share of the layers.

**Why:** the user asked to always remember filament use per model, for costs and remaining filament per roll, and to estimate electricity costs (2026-12-17).

**How to apply:** when the user says a model was printed, run `make -C models/<model> printed` (SPOOL=<id>, PERCENT=<shown> for a stopped print, NOTE=...), then show `make filament`. A new roll gets a new line in spools.csv; ask for price and weight if unknown. Related: [[use-makefiles]], [[sd-card-gcode-only]].
