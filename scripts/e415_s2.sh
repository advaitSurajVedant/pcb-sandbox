#!/bin/bash
cd /home/advait/pcb-sandbox
O=runs/builder/e415
for c in c1 c2 c3; do
 V=runs/eval/fr-keepout@v63-e14-$c/dev-v2-rs2
 for b in Aleste-520EX_aleste karabas-nano_karabas-nano-revB; do
  [ -f $O/$b.v63$c.json ] && continue
  uv run python tools/autopsy.py bundles runs/builder/e398/s2/work/$b/input.kicad_pcb --routed $V/pcbench__$b/s0/routed.kicad_pcb --designer runs/fixtures/$b/raw.kicad_pcb --json $O/$b.v63$c.json > $O/$b.v63$c.txt 2>&1
 done
done
ls $O | head -30
