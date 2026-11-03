#!/bin/bash
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e321
/usr/bin/python3 -m router.fr_keepout.chain_trunk runs/builder/e318/L/input.kicad_pcb runs/builder/e321/lanes_only.kicad_pcb runs/builder/e321/summary.json ${1:-0.127} ${2:-999} > runs/builder/e321/run.out 2> runs/builder/e321/run.err
for b in lanes_only; do tools/kicad-cli pcb drc --format json --severity-all --all-track-errors -o runs/builder/e321/drc.json runs/builder/e321/$b.kicad_pcb > /dev/null 2>&1; done
tools/kicad-cli pcb drc --format json --severity-all --all-track-errors -o runs/builder/e321/drc_base.json runs/builder/e318/L/input.kicad_pcb > /dev/null 2>&1
/usr/bin/python3 scripts/e321_drc.py > runs/builder/e321/drc_sum.txt 2>&1
