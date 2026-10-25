#!/bin/sh
# E095 step 2: Aleste through the opt-in switch, v40/v48 command + --power-first, budget 560 s, PCB_STAGES=1
cd /home/advait/pcb-sandbox
O=runs/builder/e095/v
export PCB_STAGES=1
uv run python -m router.fr_keepout $O/input.kicad_pcb $O/routed.kicad_pcb 560 0 --grid-net-width --reroute-net-width --mask-clearance --grid-rules --fr-ripup --grid-legal --dangling-clean --power-pour-after --retry-left --board-rules --power-first > $O/candidate.log 2>&1
I=runs/eval/fr-keepout@v48-e12-r1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/input.kicad_pcb
uv run python tools/autopsy.py board $O/routed.kicad_pcb --input $O/input.kicad_pcb --json $O/final.json > $O/autopsy.txt 2>&1
python3 scripts/e095_count.py $O/final.json > $O/count.txt 2>&1
python3 scripts/e095_drc.py $O/routed.kicad_pcb > $O/drc.txt 2>&1
echo done > $O/DONE
