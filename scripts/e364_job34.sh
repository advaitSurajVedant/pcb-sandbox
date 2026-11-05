#!/bin/sh
# E364 step 2 (NOT launched): 34 lay boards, arm SW1T vs RESF with E364_POPSCALE=8000. Launch:
#   tools/gpu-run e364-34 scripts/e364_job34.sh
# Arm env: RESF = E360_RESERVE=1 E360_FIX=1; E364_POPSCALE is read from the environment (applies to both arms,
# but only changes the cap under reserved lanes? NO: it changes any search, so SW1T is run first WITHOUT it).
cd /home/advait/pcb-sandbox
export E348_LOG=1
E360_OUT=runs/builder/e364/job34_sw1t uv run python router/e360_lay.py --arms SW1T --procs 12 &
E364_POPSCALE=8000 E360_OUT=runs/builder/e364/job34_resf uv run python router/e360_lay.py --arms RESF --procs 12 &
wait
