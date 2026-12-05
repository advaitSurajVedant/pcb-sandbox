#!/bin/sh
for pair in "v73-e14-q1 Balthazar poncho nunchuk pwm-2420" "v73-e14-t3 P8000_WDC"; do
  set -- $pair; run=$1; shift
  for k in "$@"; do
    d=$(ls -d runs/eval/fr-keepout@$run/dev-v2-rs2/*$k*/s0)
    n=$(basename $(dirname $d))
    mkdir -p runs/builder/e566/auto/$run
    timeout 500 uv run python tools/autopsy.py board $d/routed.kicad_pcb --input $d/input.kicad_pcb > runs/builder/e566/auto/$run/$k.out 2>&1
    echo $run $k $?
  done
done
