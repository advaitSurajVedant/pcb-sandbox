#!/bin/sh
# E079: one short v47 route with PCB_STAGES=1; prints the snapshot trace.
cd /home/advait/pcb-sandbox
D=data/boards/${1:-carte_test}
O=runs/builder/e079/t1
rm -rf $O
mkdir -p $O
PCB_STAGES=1 timeout 500 tools/q uv run python -m router.fr_keepout $D/input.kicad_pcb $O/out.kicad_pcb 200 0 --grid-net-width --reroute-net-width --mask-clearance --grid-rules --fr-ripup --grid-legal --dangling-clean --power-pour-after --retry-left 2>&1 | tail -5
cat $O/stages/trace.jsonl
