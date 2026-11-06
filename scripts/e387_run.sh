#!/bin/sh
# usage: e387_run.sh <board> <n>
cd /home/advait/pcb-sandbox
/usr/bin/python3 scripts/window_clip.py run "$1" --n "$2" > "runs/builder/e387/log_$1.txt" 2>&1
cat "runs/builder/e387/log_$1.txt" | tail -3
