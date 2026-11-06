#!/bin/sh
# usage: e389_one.sh <board> <window index> <tol um>   identity arm for one window, prints start
cd /home/advait/pcb-sandbox
E391=ident E389TOL=$3 timeout 300 /usr/bin/python3 scripts/window_clip.py run $1 --only $2 > /dev/null 2>&1
python3 -c "
import json,sys
r=json.load(open('runs/builder/e391s2/ident/$1_w$2.json'))[0]
print('$1 w$2 tol $3 start',r['start'],'snap',r['norm'].get('snap'),'secs',r['secs'])"
