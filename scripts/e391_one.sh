#!/bin/sh
# usage: e391_one.sh arm board w [R|L0|...]   (R: keep wires type route; L0: no ring links)
cd /home/advait/pcb-sandbox
case "$4" in R) export E391R=1;; R2) export E391R=2;; L0) export E391L=0;; esac
mkdir -p runs/builder/e391s2
E391=$1 timeout 500 /usr/bin/python3 scripts/window_clip.py run $2 --n 3 --only $3 2>&1 | grep '^{' | tail -3
python3 -c "
import json;r=json.load(open('runs/builder/e391s2/$1/$2_w$3.json'))[0];print({k:r.get(k) for k in ('lifted_conn','start','clip_open','norm','where','new_drc','pins')})"
sed -n '/could not be routed/,/Auto-routing stage completed/p' runs/builder/e391s2/$1/work/$2/w$3/fr.log | grep -v "^20\|Net" | head -${5:-12}
