#!/bin/sh
cd /home/advait/pcb-sandbox
echo '[["e148","pwm-2420-lus_pwm-2420-lus"]]' > runs/builder/e148/jobs_dry.json
export PCB_E148_SEQ=1 PCB_STAGES=1
uv run python -m router.e143_launch --jobs runs/builder/e148/jobs_dry.json 1 > runs/builder/e148/dry2.out 2>&1
tail -3 runs/builder/e148/dry2.out
