# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Repository tasks. Each model has its own Makefile: make -C models/<name> help

MODELS := $(patsubst models/%/Makefile,%,$(wildcard models/*/Makefile))

.PHONY: help lint new install check-all filament memory handover gcode-lint test scan scan-object scan-turned
help:
	@echo "make lint             REUSE check (licenses)"
	@echo "make new NAME=<name>  new model folder from the template"
	@echo "make install          set up the tools (./install.sh)"
	@echo "make filament         filament, time and electricity per print and model, what is left per spool, costs"
	@echo "make memory           copy Claude Code's memory to docs/memory/"
	@echo "make handover         memory copy, for another agent (see docs/HANDOVER.md)"
	@echo "make check-all        build every model and check it prints without support"
	@echo "make gcode-lint       check each model's current G-code against a model of the printer (tools/gcode-lint.py)"
	@echo "make test             self-tests of the G-code lint: hand cases, mutations of a realistic print, fuzzing"
	@echo "make scan VIDEO=<file> OUT=<dir>  phone video -> 3D mesh (COLMAP + OpenMVS, CPU; ./install.sh scan)"
	@echo "make scan-object OUT=<dir> [HEIGHT=mm]  the object off the table: closed STL <dir>/object.stl"
	@echo "make scan-turned OUT=<dir> [HEIGHT=mm]  turned object (pot, vase, cup): smooth + symmetric <dir>/object-smooth.stl, rebuilt clean <dir>/object-clean.stl"
	@echo "models: $(MODELS)  ->  make -C models/<name> help"

lint:
	reuse lint

new:
	@test -n "$(NAME)" || { echo "usage: make new NAME=<model-name>"; exit 2; }
	tools/new-model.sh $(NAME)

install:
	./install.sh

scan:
	@test -n "$(VIDEO)" -a -n "$(OUT)" || { echo "usage: make scan VIDEO=<video file> OUT=<dir> [FPS=5]"; exit 2; }
	tools/scan.sh "$(VIDEO)" "$(OUT)" $(FPS)

scan-object:
	@test -n "$(OUT)" || { echo "usage: make scan-object OUT=<scan dir> [HEIGHT=<real height in mm>]"; exit 2; }
	.venv/bin/python -I tools/scan-ground.py "$(OUT)/scene_mesh.ply" "$(OUT)/object.stl" --height-mm $(or $(HEIGHT),0)

scan-turned:
	@test -n "$(OUT)" || { echo "usage: make scan-turned OUT=<scan dir> [HEIGHT=<real height in mm>]"; exit 2; }
	.venv/bin/python -I tools/scan-revolve.py "$(OUT)/object.stl" "$(OUT)/object-smooth.stl" --fit "$(OUT)/fit.json" --height-mm $(or $(HEIGHT),0)
	blender --background --python-exit-code 1 --python tools/turned-model.py -- "$(OUT)/fit.json" "$(OUT)/object-clean.stl" $(or $(HEIGHT),0)

check-all:
	for m in $(MODELS); do $(MAKE) -C models/$$m model check || exit 1; done

gcode-lint:
	for m in $(MODELS); do $(MAKE) -s -C models/$$m gcode-lint || exit 1; done

test:
	python3 -I tools/gcode-lint-test.py
	python3 -I tools/gcode-keepout-test.py

filament:
	python3 -I tools/filament.py report

memory:
	tools/memory-dump.sh

handover: memory
