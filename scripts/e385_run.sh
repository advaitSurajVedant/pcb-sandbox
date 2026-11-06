#!/bin/sh
# usage: e385_run.sh <board> <n> <arms>   (quiet: log to runs/builder/e385/s3_<board>.log)
cd /home/advait/pcb-sandbox
/usr/bin/python3 scripts/section_route3.py run "$1" --n "$2" --arms "$3" > "runs/builder/e385/s3_$1.log" 2>&1
grep '^{' "runs/builder/e385/s3_$1.log"
grep -h "stage completed" runs/builder/e385/s3work/$1/w0/fr.log | grep -o "started.*" | cut -c1-200
