#!/bin/bash
# plain current-code v40 on flypi in a fresh Referee-like folder (no arms): does it score clean?
R=$(pwd)
D=$R/runs/builder/e189/plain/runs/eval/e189/dev-v2-rs2/pcbench__kitspace_flypi/s0
rm -rf $R/runs/builder/e189/plain
mkdir -p $D
cp $R/runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/pcbench__kitspace_flypi/s0/input.* $D/
uv run python -m router.fr_keepout $D/input.kicad_pcb $D/routed.kicad_pcb 804 0 --grid-net-width --reroute-net-width --mask-clearance --grid-rules --fr-ripup --grid-legal --dangling-clean --power-pour-after --retry-left > $D/log.json 2> $D/err.log
python3 scripts/e189_cmp.py $D/log.json $R/runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/pcbench__kitspace_flypi/s0/candidate.log | cut -c1-160
