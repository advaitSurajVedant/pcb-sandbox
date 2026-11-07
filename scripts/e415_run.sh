#!/bin/bash
# E415: bundle score for v63 c3 and v65 test arms on two boards
cd /home/advait/pcb-sandbox
O=runs/builder/e415
V63=runs/eval/fr-keepout@v63-e14-c3/dev-v2-rs2
for b in Aleste-520EX_aleste karabas-nano_karabas-nano-revB; do
  D=runs/fixtures/$b/raw.kicad_pcb
  I=runs/builder/e398/s2/work/$b/input.kicad_pcb
  uv run python tools/autopsy.py bundles $I --routed $V63/pcbench__$b/s0/routed.kicad_pcb --designer $D --json $O/$b.v63.json > $O/$b.v63.txt 2>&1
  uv run python tools/autopsy.py bundles $I --routed runs/builder/e398/s2/work/$b/routed.kicad_pcb --designer $D --json $O/$b.v65.json > $O/$b.v65.txt 2>&1
done
ls $O
