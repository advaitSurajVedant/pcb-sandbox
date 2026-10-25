#!/bin/bash
# usage: scripts/e088_core.sh <fixture>  (core alone on arm0, E088)
b=$1
O=runs/builder/e088/$b
mkdir -p $O
cp -r runs/builder/e077/e086dry/$b/arm0 $O/
/usr/bin/python3 router/e077_ceiling.py --prep3 $b $O/arm0/input.kicad_pcb $O 150 2>&1 | tail -3
