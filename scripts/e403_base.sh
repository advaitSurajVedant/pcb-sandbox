#!/bin/bash
# v63 run 3 baseline: autopsy opens + bundle score per board -> runs/builder/e403/base/<b>.txt
cd /home/advait/pcb-sandbox
R=runs/eval/fr-keepout@v63-e14-c3
mkdir -p runs/builder/e403/base
for b in pcbench__srambo_1_srambo_1 pcbench__tiny-8088_Computer pcbench__kitspace_Control_20Board pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator; do
  d=$(ls -d $R/*/$b/s* 2>/dev/null | head -1)
  echo "$b $d"
  [ -z "$d" ] && continue
  ls $d | head -3
  inp=runs/structure-freeze/dev-v2-rs2/$b/input.kicad_pcb
  uv run python tools/autopsy.py bundles $inp --routed $d/routed.kicad_pcb > runs/builder/e403/base/$b.txt 2>&1
  uv run python tools/autopsy.py board $d/routed.kicad_pcb --input $inp 2>&1 | grep -m2 '"opens"\|"free"'
done
