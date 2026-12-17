# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Repository tasks. Each model has its own Makefile: make -C models/<name> help

MODELS := $(patsubst models/%/Makefile,%,$(wildcard models/*/Makefile))

.PHONY: help lint new install check-all filament prompts memory handover
help:
	@echo "make lint             REUSE check (licenses)"
	@echo "make new NAME=<name>  new model folder from the template"
	@echo "make install          set up the tools (./install.sh)"
	@echo "make filament         filament, time and electricity per print and model, what is left per spool, costs"
	@echo "make prompts          docs/prompts.md from all session transcripts (keys redacted)"
	@echo "make memory           copy Claude Code's memory to docs/memory/"
	@echo "make handover         both, for another agent (see docs/HANDOVER.md)"
	@echo "make check-all        build every model and check it prints without support"
	@echo "models: $(MODELS)  ->  make -C models/<name> help"

lint:
	reuse lint

new:
	@test -n "$(NAME)" || { echo "usage: make new NAME=<model-name>"; exit 2; }
	tools/new-model.sh $(NAME)

install:
	./install.sh

check-all:
	for m in $(MODELS); do $(MAKE) -C models/$$m model check || exit 1; done

filament:
	python3 -I tools/filament.py report

prompts:
	python3 -I tools/prompts-log.py < /dev/null

memory:
	tools/memory-dump.sh

handover: prompts memory
