#!/bin/sh
# usage: e401_run.sh <board> <w>...  lifted re-route (not identity), 3 runs per window, E399VIA=1 E400PAD=1
cd /home/advait/pcb-sandbox
O=runs/builder/e401/runs
D=runs/builder/e401/lift
mkdir -p $O
b=$1; shift
for i in "$@"; do
  for k in 1 2 3; do
    rm -f $D/${b}_w$i.json
    E401=1 E399VIA=1 E400PAD=1 timeout 400 /usr/bin/python3 scripts/window_clip.py run $b --only $i > /dev/null 2> $O/${b}_w${i}_r$k.err
    cp $D/${b}_w$i.json $O/${b}_w${i}_r$k.json 2>/dev/null
    cp $D/work/$b/w$i/fr.log $O/${b}_w${i}_r$k.fr.log 2>/dev/null
  done
done
