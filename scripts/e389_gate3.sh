#!/bin/sh
# usage: e389_gate3.sh <board>   3 identity runs of each window w0..w2, kept as ident/<board>_w<i>_r<k>.json
cd /home/advait/pcb-sandbox
D=runs/builder/e391s2/ident
for i in 0 1 2; do
  for k in 1 2 3; do
    E391=ident timeout 400 /usr/bin/python3 scripts/window_clip.py run $1 --only $i > /dev/null 2>&1
    cp $D/$1_w$i.json $D/$1_w${i}_r$k.json 2>/dev/null
    rm -f $D/$1_w$i.json
  done
done
echo done > $D/gate3_$1.done
