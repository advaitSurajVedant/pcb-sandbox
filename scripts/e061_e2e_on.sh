#!/bin/sh
# usage: scripts/bundle_core_e2e_set.sh <step dir> <board without pcbench__ prefix>...  (run in the FOREGROUND)
cd /home/advait/pcb-sandbox
step=$1
shift
mkdir -p runs/builder/bundle-core/$step
for b in "$@"; do
  taskset -c 0-7,16-23 python3 scripts/bundle_core_e2e.py pcbench__$b 300 $step --open-space-cost >> runs/builder/bundle-core/$step/e2e_rows.txt 2>&1
done
echo DONE >> runs/builder/bundle-core/$step/e2e_rows.txt
