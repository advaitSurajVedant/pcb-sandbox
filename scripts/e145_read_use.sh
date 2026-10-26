#!/bin/sh
cd /home/advait/pcb-sandbox
for b in karabas-nano_karabas-nano-revB OpenHardwareExG_Shield_OpenHardwareExG_Shield; do
  d=runs/builder/e145/use/pcbench__$b
  echo "== $b"; ls $d | head -5
  uv run python tools/autopsy.py partial $d/routed.kicad_pcb --input $d/input.kicad_pcb 2>&1 | tail -1
done
