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
STRINGS  := export/$(NAME)-strings.json
HANGER   := export/$(NAME)-hanger.stl
HANGER_GCODE := export/$(NAME)-hanger-$(PRINTER).gcode
# the hanger ring carries the shade: three walls, solid enough, 0.2 mm layers
# (infill_line_distance too: the profile stores it as 0, and Cura takes it over the density)
HANGER_SET = support_enable=False layer_height=0.2 layer_height_0=0.2 wall_line_count=3 infill_sparse_density=40 infill_line_distance=2.0 top_layers=4 bottom_layers=4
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

.PHONY: hanger hanger-gcode help all model renders pictures gcode check sd view lint glb 3mf formats release sketchfab sketchfab-update printed gcode-lint
help:
	@echo "make model     STL only (fast, ~1 min): $(STL)"
	@echo "make renders   STL, .blend and renders/day,night,detail,below,preview.jpg (~10 min), with the hanger ring"
	@echo "make hanger    $(HANGER): the ring on the lampholder that the shade hangs from (strings)"
	@echo "make hanger-gcode  its G-code ($(HANGER_GCODE))"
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

all: model hanger check gcode hanger-gcode pictures

model: $(STL)
$(STL) $(STRINGS) &: generate.py $(wildcard sources/*)
	$(RUN) $(CURDIR)/generate.py -- --render none --no-save

hanger: $(HANGER)
$(HANGER): hanger.py $(STRINGS)
	$(PY) hanger.py $(STRINGS) $@

hanger-gcode: $(HANGER_GCODE)
$(HANGER_GCODE): $(HANGER) $(SETTINGS)
	python3 -I $(TOOLS)/cura-slice.py $(SETTINGS) $(HANGER) $@ $(HANGER_SET)
	python3 -I $(TOOLS)/gcode-check.py $@
	python3 -I $(TOOLS)/gcode-lint.py --settings $(SETTINGS) --max-retract 8 $(HANGER_SET) $@

renders: $(HANGER)
	$(RUN) $(CURDIR)/generate.py -- --render day,night,detail,below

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

sd: $(GCODE) $(HANGER_GCODE)
	@test -d $(SD) || { echo "SD card not mounted at $(SD)"; exit 1; }
	$(LINT) $(GCODE)
	cp $(GCODE) $(HANGER_GCODE) $(SD)/
	sync
	cmp $(GCODE) $(SD)/$(notdir $(GCODE))
	cmp $(HANGER_GCODE) $(SD)/$(notdir $(HANGER_GCODE))
	ls -la $(SD)/$(MODEL)-*

view:
	firefox renders/day.jpg renders/night.jpg renders/detail.jpg renders/below.jpg renders/views.jpg renders/overhangs.jpg renders/layers.jpg &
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

release: $(STL) $(TMF) $(GLB) $(GCODE) $(TXT) $(HANGER) $(HANGER_GCODE)
	gh release upload $(NAME) $^ --clobber -R niccokunzmann/3d-models

sketchfab: $(GLB)
	python3 -I $(TOOLS)/sketchfab-upload.py $(GLB) print/sketchfab.json $(VERSION) print/sketchfab-v$(VERSION).json

printed: $(GCODE)
	python3 -I $(TOOLS)/filament.py log $(MODEL) $(VERSION) $(GCODE) $(SPOOL) $(PRINTER) --percent $(PERCENT) --note "$(NOTE)"
	python3 -I $(TOOLS)/filament.py report

sketchfab-update: print/sketchfab-v$(VERSION).json
	python3 -I $(TOOLS)/sketchfab-upload.py --update print/sketchfab-v$(VERSION).json print/sketchfab.json $(VERSION)
