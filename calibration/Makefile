# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Calibration prints and results for one printer and one filament.   make help
PRINTER  ?= anycubic-vyper
FILAMENT ?= geeetech-wood-walnut
PASS      = PRINTER=$(PRINTER) FILAMENT=$(FILAMENT)

.PHONY: help new report check
help:
	@echo "Calibration for PRINTER=$(PRINTER) FILAMENT=$(FILAMENT) (set both to change)"
	@echo "make new      start results/$(PRINTER)/$(FILAMENT).yaml (fill in what you measure)"
	@echo "make report   what the results mean, and suggested settings"
	@echo "make check    every results and filament file is valid YAML"
	@echo "The test prints: the Filament Calibration Wizard app; old versions: git tags (README.md)"

new:
	python3 -I ../tools/calibration.py new $(PRINTER) $(FILAMENT)
report:
	python3 -I ../tools/calibration.py report $(PRINTER) $(FILAMENT)
check:
	python3 -I ../tools/calibration.py check
