# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Retraction tower for thin single-line walls.   make help

MODEL    := retraction-tower
PRINTER  ?= anycubic-vyper
BLENDER  ?= blender
PY       ?= ../../.venv/bin/python
SD       ?= /mnt/vyper-sd
TOOLS    := ../../tools
VERSION  := $(shell sed -n 's/^VERSION = \([0-9]*\).*/\1/p' generate.py)
NAME     := $(MODEL)-v$(VERSION)
# parameters in the file names: range of the levels (in the STL) and speed (G-code)
STL       = export/$(NAME)-$(FIRST)-$(LAST)mm.stl
GCODE     = export/$(NAME)-$(FIRST)-$(LAST)mm-$(SPEED)mms-$(PRINTER).gcode
TXT       = $(GCODE:.gcode=.txt)
SPOOL    ?= geeetech-wood-black-walnut-1
NOTE     ?=
PERCENT  ?= 100
SPEED    ?= 40
SETTINGS := print/$(PRINTER).json
# slicer overrides; the G-code lint checks the file against SETTINGS + SET
SET       = support_enable=False retraction_amount=$(FIRST) retraction_extrusion_window=$(FIRST) retraction_speed=$(SPEED) retraction_retract_speed=$(SPEED) retraction_prime_speed=$(SPEED)
LINT      = python3 -I $(TOOLS)/gcode-lint.py --settings $(SETTINGS) --max-retract $(LAST) $(SET)
FIRST    := $(shell sed -n 's/^VALUES = "\([0-9]*\).*/\1/p' generate.py)
LAST     := $(shell sed -n 's/^VALUES = ".*[^0-9]\([0-9]*\)".*/\1/p' generate.py)
RUN      := $(BLENDER) --background --python-exit-code 1 --python
LAYERS   ?= 0.3,5.1,12.1,33.1,47.1

.PHONY: help all model gcode check pictures sd view printed gcode-lint
help:
	@echo "make model     STL: $(STL) (retraction mm per level: see VALUES in generate.py)"
	@echo "make gcode     slice (supports off), set the retraction per level at $(SPEED) mm/s, settings .txt"
	@echo "make check     slice with Cura's automatic support ON; fails if any support is generated"
	@echo "make pictures  renders/views.jpg, overhangs.jpg, layers.jpg"
	@echo "make sd        copy only the G-code to the top of the SD card $(SD)/"
	@echo "make gcode-lint check the G-code against a model of the printer (tools/gcode-lint.py)"
	@echo "make view      pictures in Firefox, STL in F3D"
	@echo "make printed   log a print (SPOOL=$(SPOOL), PERCENT=, NOTE=)"

all: model check gcode pictures

model: $(STL)
$(STL) export/levels.json: generate.py $(TOOLS)/test-tower.py
	$(PY) generate.py --out $(STL)

gcode: $(GCODE) $(TXT)
$(GCODE): $(STL) $(SETTINGS) $(TOOLS)/gcode-retract.py
	python3 -I $(TOOLS)/cura-slice.py $(SETTINGS) $(STL) export/.flat.gcode $(SET)
	python3 -I $(TOOLS)/gcode-retract.py export/.flat.gcode $@ export/levels.json --speed $(SPEED)
	rm -f export/.flat.gcode
	python3 -I $(TOOLS)/gcode-check.py $@
	$(LINT) $@
$(TXT): $(GCODE) print/notes.txt $(TOOLS)/print-settings.py
	python3 -I $(TOOLS)/print-settings.py $(SETTINGS) $(GCODE) print/notes.txt $@ \
	  retraction_amount="$(FIRST) to $(LAST) mm by level (see levels.json)" retraction_speed=$(SPEED)

check: $(STL)
	python3 -I $(TOOLS)/cura-slice.py $(SETTINGS) $(STL) export/.support-check.gcode support_enable=True support_type=everywhere
	python3 -I $(TOOLS)/gcode-check.py --no-support export/.support-check.gcode
	rm -f export/.support-check.gcode

pictures: $(GCODE)
	$(RUN) $(CURDIR)/$(TOOLS)/preview.py -- $(CURDIR)
	$(PY) $(TOOLS)/gcode-layers.py $(GCODE) renders/layers.jpg $(LAYERS)

gcode-lint: $(GCODE)
	$(LINT) $(GCODE)

sd: $(GCODE)
	@test -d $(SD) || { echo "SD card not mounted at $(SD)"; exit 1; }
	$(LINT) $(GCODE)
	cp $(GCODE) $(SD)/
	sync
	cmp $(GCODE) $(SD)/$(notdir $(GCODE))
	ls -la $(SD)/$(MODEL)-*

view:
	firefox renders/views.jpg renders/overhangs.jpg renders/layers.jpg &
	f3d $(STL) &

printed: $(GCODE)
	python3 -I $(TOOLS)/filament.py log $(MODEL) $(VERSION) $(GCODE) $(SPOOL) $(PRINTER) --percent $(PERCENT) --note "$(NOTE)"
	python3 -I $(TOOLS)/filament.py report
