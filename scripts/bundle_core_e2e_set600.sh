#!/bin/sh
# usage: scripts/bundle_core_e2e_set600.sh <step dir> <board without pcbench__ prefix>...  (FOREGROUND, budget 600)
cd /home/advait/pcb-sandbox
step=$1
shift
mkdir -p runs/builder/bundle-core/$step
for b in "$@"; do
  taskset -c 0-7,16-23 python3 scripts/bundle_core_e2e.py pcbench__$b 600 $step >> runs/builder/bundle-core/$step/e2e_rows.txt 2>&1
done
echo DONE >> runs/builder/bundle-core/$step/e2e_rows.txt
