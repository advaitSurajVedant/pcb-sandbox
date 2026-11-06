#!/bin/sh
# usage: e400_armP.sh <board> <w> [<w>...]  3 runs per window, arm P (E400PAD=1, on top of E399VIA=1 like E399's identity runs)
cd /home/advait/pcb-sandbox
D=runs/builder/e391s2/ident
O=runs/builder/e400/armP
mkdir -p $O
b=$1; shift
for i in "$@"; do
  for k in 1 2 3; do
    rm -f $D/${b}_w$i.json
    E391=ident E399VIA=1 E400PAD=1 timeout 400 /usr/bin/python3 scripts/window_clip.py run $b --only $i > /dev/null 2> $O/${b}_w${i}_r$k.err
    cp $D/${b}_w$i.json $O/${b}_w${i}_r$k.json 2>/dev/null
    cp $D/work/$b/w$i/fr.log $O/${b}_w${i}_r$k.fr.log 2>/dev/null
  done
done
