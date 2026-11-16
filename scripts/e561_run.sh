#!/bin/bash
cd /home/advait/pcb-sandbox
for v in 71 72; do
d="runs/eval/fr-keepout@v$v-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0"
uv run python tools/autopsy.py board "$d/routed.kicad_pcb" --input "$d/input.kicad_pcb" > runs/builder/e561/a$v.txt 2>&1
echo $v $?; wc -c runs/builder/e561/a$v.txt
done
