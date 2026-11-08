#!/bin/bash
# E449: autopsy of the four E439 routed boards -> runs/builder/e449/*.json
cd /home/advait/pcb-sandbox
W=runs/builder/e439/c1/work
mkdir -p runs/builder/e449
for b in karabas-nano_karabas-nano-revB kitspace_120-channel-test-board; do
  for k in bf plain; do
    uv run python tools/autopsy.py board $W/$k-$b/routed.kicad_pcb --input $W/$k-$b/input.kicad_pcb \
      --json runs/builder/e449/$k-$b.json > runs/builder/e449/$k-$b.txt 2> runs/builder/e449/$k-$b.err
    echo $k $b $?
  done
done
