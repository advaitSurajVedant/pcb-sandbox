#!/bin/sh
# Dry 1: PSLab plan arm, stop once the import snapshot (01-import) exists.
cd /home/advait/pcb-sandbox
D=runs/builder/e148/d1
rm -rf $D/stages $D/routed.kicad_pcb
PCB_STAGES=1 PCB_E136=1 PCB_E138_ARM=A PCB_E140_ARM=K15 uv run python -m router.fr_keepout $D/input.kicad_pcb $D/routed.kicad_pcb 1000 1 > $D/log.json 2> $D/err.log &
P=$!
i=0
while [ $i -lt 170 ]; do
  if ls $D/stages/01-*.kicad_pcb >/dev/null 2>&1; then sleep 5; break; fi
  sleep 5; i=$((i+1))
done
kill $P 2>/dev/null
pkill -P $P 2>/dev/null
ls $D/stages
