# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# Eye shapes: the SVG table and the 3D eyes on pegs.   make help

VERSION := $(shell sed -n 's/^VERSION = \([0-9]*\).*/\1/p' pegs.py)
NAME    := eye-shapes-v$(VERSION)
TOOLS   := ../../tools
PY      ?= ../../.venv/bin/python
RUN     := nice -n 15 blender --background --python-exit-code 1 --python $(CURDIR)/pegs.py --
ALL     := export/$(NAME)-all.stl
# only the machine and speeds of this profile matter for the support check
CHECK_SETTINGS := ../rose-lampshade/print/anycubic-vyper.json
SUPPORT_ANGLE  ?= 70

# one pair of every shape in these sizes on one bed
SIZES   ?= 5,8,10
comma   := ,
PLATE   := export/$(NAME)-plate-$(subst $(comma),-,$(SIZES))mm.stl

.PHONY: help svg model plate renders check gcode-lint
help:
	@echo "make svg      export/$(NAME).svg: the flat table"
	@echo "make model    STL per shape and size (a pair), and $(ALL) with all of them (~20 s)"
	@echo "make plate SIZES=5,8,10  $(PLATE): a pair of every shape in these sizes"
	@echo "make renders  renders/pegs-front.jpg and pegs-print.jpg (~2 min, 6 threads)"
	@echo "make check    slice every pair with Cura's automatic support ON; fails if any support is generated"

svg:
	python3 generate.py export/$(NAME).svg

model: $(ALL)
$(ALL): pegs.py generate.py
	$(RUN) --stl

plate: $(PLATE)
$(PLATE): pegs.py generate.py
	$(RUN) --plate $(SIZES)

renders:
	$(RUN) --render $(CURDIR)/renders
	$(PY) -c "from PIL import Image; [Image.open(f'renders/{n}.png').convert('RGB').resize((800, 378)).save(f'renders/{n}.jpg', quality=85) for n in ('pegs-front', 'pegs-print')]"
	rm renders/pegs-front.png renders/pegs-print.png

check: $(ALL)
	set -e; for f in export/$(NAME)-[a-z]*[0-9]mm.stl; do case $$f in *-plate-*) continue;; esac; \
	  python3 -I $(TOOLS)/cura-slice.py $(CHECK_SETTINGS) $$f export/.support-check.gcode support_enable=True support_type=everywhere support_angle=$(SUPPORT_ANGLE) layer_height=0.1 wall_line_count=3; \
	  python3 -I $(TOOLS)/gcode-check.py --no-support export/.support-check.gcode; done; rm export/.support-check.gcode

gcode-lint:
	@echo "eye-shapes: no G-code yet"
