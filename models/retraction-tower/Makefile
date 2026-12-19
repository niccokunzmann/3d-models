# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicco Kunzmann
# retraction-tower: a calibration print (see generate.py and README.md).   make help
MODEL    := retraction-tower
SPEED    ?= 40
comma    := ,
VALUES   := $(subst $(comma), ,$(shell sed -n 's/^VALUES = "\([0-9,]*\)".*/\1/p' generate.py))
FIRST    := $(firstword $(VALUES))
LAST     := $(lastword $(VALUES))
SPARAMS  := $(FIRST)-$(LAST)mm
PARAMS   := $(FIRST)-$(LAST)mm-$(SPEED)mms
GENDEPS   = $(TOOLS)/test-tower.py
TESTSET   = retraction_amount=$(FIRST) retraction_extrusion_window=$(FIRST) retraction_speed=$(SPEED) retraction_retract_speed=$(SPEED) retraction_prime_speed=$(SPEED)
POST     := gcode-retract.py
POSTARGS  = --speed $(SPEED)
LINTOPT   = --max-retract $(LAST)
TXTSET    = retraction_amount="$(FIRST) to $(LAST) mm by level (see levels.json)"
LAYERS   := 0.3,5.1,12.1,25.1,40.1
include ../../tools/calibration.mk
