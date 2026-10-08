#!/bin/sh
# Informational rerun of fr-keepout on the 6 smoke boards that had renamed copper layers (pcb-827). Prints one line per board.
cd "$(dirname "$0")/.." || exit 1
B="sonde_xilinx pic_programmer flat_hierarchy complex_hierarchy interf_u kit-dev-coldfire"
rm -rf runs/tmp/v2; mkdir -p runs/tmp/v2
for b in $B; do
  mkdir -p runs/tmp/v2/$b
  (timeout 280 uv run python -m router.fr_keepout runs/suites/smoke/$b/input.kicad_pcb runs/tmp/v2/$b/out.kicad_pcb 120 0 \
     > runs/tmp/v2/$b/info.json 2> runs/tmp/v2/$b/err.txt; echo $? > runs/tmp/v2/$b/exit) &
done
wait
for b in $B; do
  echo "$b exit=$(cat runs/tmp/v2/$b/exit)$(python3 -c "import json,sys;d=json.loads(open('runs/tmp/v2/$b/info.json').read().strip().splitlines()[-1]);print(d.get('output'),d.get('fr_final'))" 2>&1 | tail -1)"
done
