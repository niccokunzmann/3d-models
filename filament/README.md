<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<!-- SPDX-FileCopyrightText: 2026 Nicco Kunzmann -->

# Print log: filament, electricity and costs

What every print used (filament and electricity), what it cost, and how much is left on each
spool. Show it with `make filament` (in the repository root).

- `prints.csv`: one line per print. Add one after printing with `make -C models/<model> printed`.
  Options: `SPOOL=<id>` for another roll, `NOTE="..."`, and `PERCENT=40` for a print that was
  stopped or failed at 40 % on the printer's screen. That percent is taken as a share of the
  layers: the printer's percent runs ahead of the filament at first, so 50 % on the screen is
  about 55–60 % of the filament.
- `spools.csv`: one line per roll: material, colour, diameter, density, net weight, price,
  currency, link. A new roll gets a new id (`…-2`).
- `printers.csv`: average power while printing. The Vyper's 100 W is an estimate; a plug-in
  energy meter gives the real value.
- `electricity.csv`: price per kWh from a date on; a print uses the price valid on its date.
  The values are the UK Ofgem price cap; replace them with your own tariff.

Metres and hours come from the G-code (Cura), grams from the spool's diameter and density, kWh
from the hours and the printer's power. All of them are estimates (filament a few percent,
electricity maybe ±30 % until measured).
