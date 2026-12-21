# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Shared rules of the calibration prints (models/*-test, models/*-tower; since 2026-12-21 only in git tags). A test's Makefile sets
#   MODEL     the model name
#   SPARAMS   parameters in the STL name (optional), PARAMS: in the G-code name (optional)
#   TESTSET   the test's own slicer settings (key=value; they win over the filament's)
#   POST      tools/<script> that rewrites the sliced G-code per level (in out levels.json POSTARGS)
#   LINTOPT   extra options for tools/gcode-lint.py; EXTRACHECK: one more command on the G-code ($@)
#   TXTSET    extra key=value lines for the settings .txt; LAYERS: heights for renders/layers.jpg
#   CHECK     no: skip the support check (a test that needs overhangs on purpose)
# and then: include ../../tools/calibration.mk
# Every print is for one printer and one filament: make gcode PRINTER=anycubic-vyper FILAMENT=geeetech-wood-walnut
# The G-code is named <model>-v<N>[-<params>]-<filament>-<printer>.gcode.

PRINTER  ?= anycubic-vyper
FILAMENT ?= geeetech-wood-walnut
BLENDER  ?= blender
PY       ?= ../../.venv/bin/python
SD       ?= /mnt/vyper-sd
TOOLS    := ../../tools
CAL      := ../../calibration
NOTE     ?=
PERCENT  ?= 100
CHECK    ?= yes
LAYERS   ?= 0.3,2.1,4.1
VERSION  := $(shell sed -n 's/^VERSION = \([0-9]*\).*/\1/p' generate.py)
NAME     := $(MODEL)-v$(VERSION)
STL      := export/$(NAME)$(if $(SPARAMS),-$(SPARAMS)).stl
GCODE    := export/$(NAME)$(if $(PARAMS),-$(PARAMS))-$(FILAMENT)-$(PRINTER).gcode
TXT      := $(GCODE:.gcode=.txt)
SETTINGS := $(CAL)/printers/$(PRINTER).json
FILFILE  := $(CAL)/filaments/$(FILAMENT).yaml
FSET     := $(shell python3 -I $(TOOLS)/calibration.py cura-args $(FILAMENT))
SPOOL    ?= $(shell python3 -I $(TOOLS)/calibration.py spool $(FILAMENT))
ifeq ($(FSET),)
$(error no slicer settings for filament $(FILAMENT): see $(CAL)/filaments/)
endif
SET       = support_enable=False $(FSET) $(TESTSET)
LINT      = python3 -I $(TOOLS)/gcode-lint.py --settings $(SETTINGS) $(LINTOPT) $(SET)
RUN      := $(BLENDER) --background --python-exit-code 1 --python

.DELETE_ON_ERROR:
.PHONY: help all model gcode check pictures sd view printed gcode-lint name
help:
	@echo "$(MODEL) for $(PRINTER) with $(FILAMENT) (PRINTER=, FILAMENT= to change)"
	@echo "make model     STL: $(STL)"
	@echo "make gcode     $(GCODE) + settings .txt (checked by tools/gcode-lint.py)"
	@echo "make check     slice with Cura's automatic support ON; fails if any support is generated"
	@echo "make pictures  renders/views.jpg, overhangs.jpg, layers.jpg"
	@echo "make sd        copy only the G-code to the top of the SD card $(SD)/"
	@echo "make printed   log a print (SPOOL=$(SPOOL), PERCENT=, NOTE=); results: make -C ../../calibration new/report"
	@echo "make view      pictures in Firefox, STL in F3D"

all: model check gcode pictures

name:
	@echo $(notdir $(GCODE))

model: $(STL)
$(STL): generate.py $(TOOLS)/calib_parts.py $(GENDEPS)
	$(PY) generate.py --out $@

gcode: $(GCODE) $(TXT)
$(GCODE): $(STL) $(SETTINGS) $(FILFILE) $(TOOLS)/calibration.py $(if $(POST),$(TOOLS)/$(POST))
	python3 -I $(TOOLS)/cura-slice.py $(SETTINGS) $(STL) export/.flat.gcode $(SET)
	$(if $(POST),python3 -I $(TOOLS)/$(POST) export/.flat.gcode $@ export/levels.json $(POSTARGS),mv export/.flat.gcode $@)
	rm -f export/.flat.gcode
	python3 -I $(TOOLS)/gcode-check.py $@
	$(LINT) $@
	$(EXTRACHECK)
$(TXT): $(GCODE) print/notes.txt $(TOOLS)/print-settings.py
	python3 -I $(TOOLS)/print-settings.py $(SETTINGS) $(GCODE) print/notes.txt $@ $(SET) $(TXTSET)

check: $(STL)
ifeq ($(CHECK),no)
	@echo "support check skipped: $(MODEL) has overhangs on purpose"
else
	python3 -I $(TOOLS)/cura-slice.py $(SETTINGS) $(STL) export/.support-check.gcode $(FSET) $(TESTSET) support_enable=True support_type=everywhere
	python3 -I $(TOOLS)/gcode-check.py --no-support export/.support-check.gcode
	rm -f export/.support-check.gcode
endif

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
	ls -la $(SD)/$(notdir $(GCODE))

view:
	firefox renders/views.jpg renders/overhangs.jpg renders/layers.jpg &
	f3d $(STL) &

printed: $(GCODE)
	python3 -I $(TOOLS)/filament.py log $(MODEL) $(VERSION) $(GCODE) $(SPOOL) $(PRINTER) --percent $(PERCENT) --note "$(NOTE)"
	python3 -I $(TOOLS)/filament.py report
