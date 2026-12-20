# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Build, check and print the rose lamp shade.   make help
# The version comes from VERSION in generate.py; files are named $(MODEL)-v<N>...

MODEL    := rose-lampshade
PRINTER  ?= anycubic-vyper
BLENDER  ?= blender
PY       ?= ../../.venv/bin/python
SD       ?= /mnt/vyper-sd
TOOLS    := ../../tools
VERSION  := $(shell sed -n 's/^VERSION = \([0-9]*\).*/\1/p' generate.py)
NAME     := $(MODEL)-v$(VERSION)
STL      := export/$(NAME).stl
BLEND    := $(NAME).blend
GCODE    := export/$(NAME)-$(PRINTER).gcode
TXT      := export/$(NAME)-$(PRINTER).txt
GLB      := export/$(NAME).glb
TMF      := export/$(NAME).3mf
COLOR    ?= \#7A0A0F
SPOOL    ?= silk-pla-black-red-1
NOTE     ?=
PERCENT  ?= 100
SETTINGS := print/$(PRINTER).json
# slicer overrides; the G-code lint checks the file against SETTINGS + SET
SET       = support_enable=False
LINT      = python3 -I $(TOOLS)/gcode-lint.py --settings $(SETTINGS) --max-retract 8 $(SET)
RUN      := $(BLENDER) --background --python-exit-code 1 --python
LAYERS   ?= 0.3,1.4,40.1,120.1,149.5

.PHONY: help all model renders pictures gcode check sd view lint glb 3mf formats release sketchfab sketchfab-update printed gcode-lint
help:
	@echo "make model     STL only (fast, ~1 min): $(STL)"
	@echo "make renders   STL, .blend and renders/day,night,detail,top,preview.jpg (~10 min)"
	@echo "make gcode     slice for the $(PRINTER) (supports off) + settings .txt"
	@echo "make check     slice with Cura's automatic support ON (support angle $(SUPPORT_ANGLE) deg); fails if any support is generated"
	@echo "make pictures  renders/views.jpg, overhangs.jpg, layers.jpg"
	@echo "make all       model, check, gcode, pictures"
	@echo "make sd        copy only the G-code to the top of the SD card $(SD)/ (the Vyper does not read folders)"
	@echo "make gcode-lint check the G-code against a model of the printer (tools/gcode-lint.py)"
	@echo "make view      open the pictures in Firefox and the STL in the F3D viewer"
	@echo "make printed   log a print of $(GCODE): filament, time, electricity (SPOOL=$(SPOOL), PERCENT=<shown when stopped>, NOTE=...)"
	@echo "make formats   all three file formats: STL, 3MF (printing), GLB (viewing)"
	@echo "make glb       $(GLB): for viewing (Sketchfab, web, AR), wood colour"
	@echo "make 3mf       $(TMF): for printing, with units"
	@echo "make release   attach STL, 3MF, GLB, G-code, settings to the GitHub release $(NAME)"
	@echo "make sketchfab upload the GLB to Sketchfab as a draft (links to the release, pictures from GitHub)"
	@echo "make sketchfab-update  update title, description, pictures and tags of the uploaded v$(VERSION)"
	@echo "version $(VERSION): $(NAME)"

all: model check gcode pictures

model: $(STL)
$(STL): generate.py $(wildcard sources/*)
	$(RUN) $(CURDIR)/generate.py -- --render none --no-save

renders:
	$(RUN) $(CURDIR)/generate.py -- --render day,night,detail,top

gcode: $(GCODE) $(TXT)
$(GCODE): $(STL) $(SETTINGS)
	python3 -I $(TOOLS)/cura-slice.py $(SETTINGS) $(STL) $@ $(SET)
	python3 -I $(TOOLS)/gcode-check.py $@
	$(LINT) $@
$(TXT): $(GCODE) print/notes.txt $(TOOLS)/print-settings.py
	python3 -I $(TOOLS)/print-settings.py $(SETTINGS) $(GCODE) print/notes.txt $@

# The rose is designed to 58 deg from vertical (70 deg printed fine): Cura may add no support for 60 deg
SUPPORT_ANGLE ?= 60
check: $(STL)
	python3 -I $(TOOLS)/cura-slice.py $(SETTINGS) $(STL) export/.support-check.gcode support_enable=True support_type=everywhere support_angle=$(SUPPORT_ANGLE)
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
	firefox renders/day.jpg renders/night.jpg renders/detail.jpg renders/top.jpg renders/views.jpg renders/overhangs.jpg renders/layers.jpg &
	f3d $(STL) &

lint:
	cd ../.. && reuse lint

formats: $(STL) $(TMF) $(GLB)
	@ls -la $^

glb: $(GLB)
$(GLB): $(BLEND) $(TOOLS)/export-glb.py
	$(RUN) $(CURDIR)/$(TOOLS)/export-glb.py -- $(CURDIR)/$(BLEND) $(CURDIR)/$@ "Lampshade" "$(COLOR)" 0.55

3mf: $(TMF)
$(TMF): $(STL) $(TOOLS)/stl-to-3mf.py
	$(PY) $(TOOLS)/stl-to-3mf.py $(STL) $@ "Rose lamp shade v$(VERSION)"

release: $(STL) $(TMF) $(GLB) $(GCODE) $(TXT)
	gh release upload $(NAME) $^ --clobber -R niccokunzmann/3d-models

sketchfab: $(GLB)
	python3 -I $(TOOLS)/sketchfab-upload.py $(GLB) print/sketchfab.json $(VERSION) print/sketchfab-v$(VERSION).json

printed: $(GCODE)
	python3 -I $(TOOLS)/filament.py log $(MODEL) $(VERSION) $(GCODE) $(SPOOL) $(PRINTER) --percent $(PERCENT) --note "$(NOTE)"
	python3 -I $(TOOLS)/filament.py report

sketchfab-update: print/sketchfab-v$(VERSION).json
	python3 -I $(TOOLS)/sketchfab-upload.py --update print/sketchfab-v$(VERSION).json print/sketchfab.json $(VERSION)
