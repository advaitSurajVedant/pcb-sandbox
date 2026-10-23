#!/bin/bash
# usage: bcvs8_prof.sh <board id> <tag>   (core-only profile, step 8)
cd /home/advait/pcb-sandbox
D=runs/builder/bundle-core/step10
mkdir -p $D/$2
taskset -c 0-7,16-23 /usr/bin/python3 -m cProfile -o $D/$2.prof -m router.bundle_core \
  runs/suites/dev-v2/$1/input.kicad_pcb $D/$2/core_stage.kicad_pcb 600 0 --core-only 2>&1 | tail -8
