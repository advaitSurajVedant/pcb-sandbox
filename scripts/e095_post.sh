#!/bin/sh
O=runs/builder/e095
I="runs/eval/fr-keepout@v48-e12-r1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/input.kicad_pcb"
/usr/bin/python3 scripts/e095_merge.py $O/power.kicad_pcb $O/final.kicad_pcb $O/merged.kicad_pcb 2>&1 | tail -3
uv run python tools/autopsy.py board $O/merged.kicad_pcb --input "$I" --json $O/merged.json >/dev/null 2>&1
python3 scripts/e095_count.py $O/merged.json | head -2
python3 scripts/e095_drc.py $O/merged.kicad_pcb
