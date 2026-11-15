#!/bin/bash
B=runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2
for p in srambo_1_srambo_1:srambo Aleste-520EX_aleste:aleste; do
  d=pcbench__${p%%:*}; n=${p##*:}; W=$TMPDIR/e558_$n; mkdir -p $W
  cp $B/$d/s0/stages/01-import.kicad_pcb $W/routed.kicad_pcb
  cp $B/$d/s0/routed.kicad_pro $W/routed.kicad_pro; cp $B/$d/s0/routed.kicad_dru $W/routed.kicad_dru
  tools/kicad-cli pcb drc --format json --severity-all --units mm -o runs/builder/e558/drc_$n.json $W/routed.kicad_pcb 2>&1 | tail -1
done
