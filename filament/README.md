<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 Nicco Kunzmann -->

# Filament log

What every print used and how much is left on each spool, for costs and for knowing when a roll
runs out. Show it with `make filament` (in the repository root).

- `spools.csv`: one line per spool (roll): material, colour, diameter, density, net weight, price
  (empty = not known yet), currency, link. A new roll gets a new id (`…-2`).
- `prints.csv`: one line per print. Add one after printing with
  `make -C models/<model> printed` (`SPOOL=<id>` for another roll, `NOTE="failed at 40 %"` for
  notes). It reads the filament length from the G-code header (Cura) and turns it into grams with
  the spool's diameter and density.
- Cost of a print = grams × price ÷ net weight of its spool.

Weights are computed from the slicer's length, so they are estimates (a few percent).
