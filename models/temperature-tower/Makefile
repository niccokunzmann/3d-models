# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# temperature-tower: a calibration print (see generate.py and README.md).   make help
MODEL    := temperature-tower
comma    := ,
VALUES   := $(subst $(comma), ,$(shell sed -n 's/^VALUES = "\([0-9,]*\)".*/\1/p' generate.py))
FIRST    := $(firstword $(VALUES))
LAST     := $(lastword $(VALUES))
SPARAMS  := $(FIRST)-$(LAST)C
PARAMS   := $(FIRST)-$(LAST)C
GENDEPS   = $(TOOLS)/test-tower.py
TESTSET   = material_print_temperature=$(FIRST) material_print_temperature_layer_0=$(FIRST)
POST     := gcode-temps.py
TXTSET    = material_print_temperature="$(subst $(eval) ,$(comma),$(VALUES)) C by level (see levels.json)"
LAYERS   := 0.3,5.1,12.1,25.1,40.1
include ../../tools/calibration.mk
