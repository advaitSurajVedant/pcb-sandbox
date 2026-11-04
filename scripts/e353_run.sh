#!/bin/sh
# usage: scripts/e353_run.sh ARM [board,board,...]   (lay only, 16 procs; all lay boards when none given)
cd /home/advait/pcb-sandbox
ARM=$1
B=${2:-}
if [ -n "$B" ]; then
  uv run python router/e346_run.py --arms $ARM --boards $B --procs 16 > runs/builder/e352/run3_$ARM.log 2>&1
else
  uv run python router/e346_run.py --arms $ARM --procs 16 > runs/builder/e352/run3_$ARM.log 2>&1
fi
echo done $ARM
