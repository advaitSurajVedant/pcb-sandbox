#!/bin/bash
# usage: e101_run3.sh <tag> <window 0/1> <fix 0/1>; runs the 3 boards in parallel (xargs -P), 450 s each
cd /home/advait/pcb-sandbox
export E101_TAG=$1
[ "$2" = 1 ] && export E101_WINDOW=1
if [ "$3" = 1 ]; then export BUNDLE_REFILL=1 BUNDLE_HOLES=1; fi
[ "$4" = 1 ] && export BUNDLE_NOCUT=1
[ "$5" = 1 ] && export BUNDLE_VIAS=1
printf '%s\n' PSLab karabas-nano P8000 | xargs -P 3 -I{} sh -c 'python3 scripts/e100_d003.py {} 450 > runs/builder/e101_'$1'_{}.log 2>&1'
