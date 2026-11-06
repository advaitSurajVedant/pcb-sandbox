#!/bin/sh
# usage: e401own_all.sh <board>...  : 3 windows each, E401OWN=1 arm, one run per window -> runs/builder/e401/own/
cd /home/advait/pcb-sandbox
O=runs/builder/e401/own
D=runs/builder/e401/lift
mkdir -p $O
for b in "$@"; do
  for i in 0 1 2; do
    rm -f $D/${b}_w$i.json
    E401=1 E401OWN=1 E399VIA=1 E400PAD=1 timeout 400 /usr/bin/python3 scripts/window_clip.py run $b --only $i > /dev/null 2> $O/${b}_w$i.err
    cp $D/${b}_w$i.json $O/${b}_w$i.json 2>/dev/null
  done
done
