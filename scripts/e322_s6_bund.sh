#!/bin/sh
cd /home/advait/pcb-sandbox
R=/tmp/claude-1000/e155cases/pcbench__Aleste-520EX_aleste/reference.kicad_pcb
for a in T C; do
  uv run python tools/autopsy.py bundles runs/builder/e322/$a/input.kicad_pcb --routed runs/builder/e322/$a/routed.kicad_pcb --designer $R > runs/builder/e322/bund_$a.txt 2>&1
  echo == $a; tail -n 6 runs/builder/e322/bund_$a.txt
done
