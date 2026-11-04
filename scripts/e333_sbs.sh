#!/bin/bash
# E333: side-by-side mm per board: planned (kept_all), plain, whole.
cd /home/advait/pcb-sandbox
for B in kitspace_Control_20Board karabas-nano_karabas-nano-revB srambo_1_srambo_1; do
  P=$(uv run python tools/autopsy.py bundles runs/builder/e332/$B/input.kicad_pcb --routed runs/builder/e332/$B/kept_all.kicad_pcb | head -1 | grep -o 'ours [0-9.]* mm')
  A=$(head -1 runs/builder/e333/$B/plain/bundles.txt | grep -o 'ours [0-9.]* mm')
  W=$(head -1 runs/builder/e333/$B/whole/bundles.txt | grep -o 'ours [0-9.]* mm')
  echo "$B planned: $P | plain: $A | whole: $W"
done
