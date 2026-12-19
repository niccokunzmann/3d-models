# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Temperature tower for thin single-line walls.   make help

MODEL    := temperature-tower
PRINTER  ?= anycubic-vyper
BLENDER  ?= blender
PY       ?= ../../.venv/bin/python
SD       ?= /mnt/vyper-sd
TOOLS    := ../../tools
VERSION  := $(shell sed -n 's/^VERSION = \([0-9]*\).*/\1/p' generate.py)
NAME     := $(MODEL)-v$(VERSION)
# parameters in the file names: nozzle temperatures of the levels, bottom to top
STL       = export/$(NAME)-$(FIRST)-$(LAST)C.stl
GCODE     = export/$(NAME)-$(FIRST)-$(LAST)C-$(PRINTER).gcode
TXT       = $(GCODE:.gcode=.txt)
SPOOL    ?= geeetech-wood-black-walnut-1
NOTE     ?=
PERCENT  ?= 100
TEMPS    ?= 220,215,210,205,200,195,190
SETTINGS := print/$(PRINTER).json
# slicer overrides; the G-code lint checks the file against SETTINGS + SET
SET       = support_enable=False material_print_temperature=$(FIRST) material_print_temperature_layer_0=$(FIRST)
LINT      = python3 -I $(TOOLS)/gcode-lint.py --settings $(SETTINGS) $(SET)
comma    := ,
FIRST    := $(firstword $(subst $(comma), ,$(TEMPS)))
LAST     := $(lastword $(subst $(comma), ,$(TEMPS)))
RUN      := $(BLENDER) --background --python-exit-code 1 --python
LAYERS   ?= 0.3,5.1,12.1,33.1,47.1

.PHONY: help all model gcode check pictures sd view printed gcode-lint
help:
	@echo "make model     STL: $(STL) (levels $(TEMPS) C)"
	@echo "make gcode     slice (supports off), insert the temperature steps, settings .txt"
	@echo "make check     slice with Cura's automatic support ON; fails if any support is generated"
	@echo "make pictures  renders/views.jpg, overhangs.jpg, layers.jpg"
	@echo "make sd        copy only the G-code to the top of the SD card $(SD)/"
	@echo "make gcode-lint check the G-code against a model of the printer (tools/gcode-lint.py)"
	@echo "make view      pictures in Firefox, STL in F3D"
	@echo "make printed   log a print (SPOOL=$(SPOOL), PERCENT=, NOTE=)"

all: model check gcode pictures

model: $(STL)
$(STL) export/levels.json: generate.py
	$(PY) generate.py --temps $(TEMPS) --out $(STL)

gcode: $(GCODE) $(TXT)
$(GCODE): $(STL) $(SETTINGS) $(TOOLS)/gcode-temps.py
	python3 -I $(TOOLS)/cura-slice.py $(SETTINGS) $(STL) export/.flat.gcode $(SET)
	python3 -I $(TOOLS)/gcode-temps.py export/.flat.gcode $@ export/levels.json
	rm -f export/.flat.gcode
	python3 -I $(TOOLS)/gcode-check.py $@
	$(LINT) $@
$(TXT): $(GCODE) print/notes.txt $(TOOLS)/print-settings.py
	python3 -I $(TOOLS)/print-settings.py $(SETTINGS) $(GCODE) print/notes.txt $@ \
	  material_print_temperature="$(TEMPS) by level" material_print_temperature_layer_0=$(FIRST)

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
