#!/bin/bash
# usage: e189_run.sh <board-substring> <budget_s>  (run after e189_setup.sh; foreground)
B=$1
R=$(pwd)
D=$(ls -d $R/runs/builder/e189/$B/runs/eval/e189/dev-v2-rs2/*/s0)
BN=$(basename $(dirname $D))
export PCB_SUITE_BOARD_DIR=$R/runs/wt/e14-v53-r1/runs/suites/dev-v2-rs2/$BN
uv run python -m router.fr_keepout.e182_both $D/input.kicad_pcb $D/routed.kicad_pcb $2 0 --grid-net-width --reroute-net-width --mask-clearance --grid-rules --fr-ripup --grid-legal --dangling-clean --power-pour-after --retry-left
cat $D/e182.json
