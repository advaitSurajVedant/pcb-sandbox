#!/bin/sh
exec /usr/bin/python3 scripts/e095_power.py "runs/eval/fr-keepout@v48-e12-r1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/input.kicad_pcb" runs/builder/e095/power.kicad_pcb ${1:-140} ${2:-0.2}
