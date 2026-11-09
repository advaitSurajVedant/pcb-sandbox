#!/bin/sh
# usage: _e472_flip.sh <rows to flip, e.g. U1@154> <stub factor>
cd /home/advait/pcb-sandbox
export E472_FLIP="$1"
export E472_STUBK="$2"
timeout 580 /usr/bin/python3 scripts/e472_s1.py > runs/builder/e472/log_flip_tmp.txt 2>&1
/usr/bin/python3 scripts/_e472_show3.py runs/builder/e472_U1154
