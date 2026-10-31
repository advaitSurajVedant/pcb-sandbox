#!/bin/sh
# E253: build the H (fix) and S (free) arm inputs for P8000 under runs/builder/e253/{fix,free}
cd /home/advait/pcb-sandbox || exit 1
S=runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/s0
W=runs/builder/e253
for m in fix free; do
  mkdir -p $W/$m
  /usr/bin/python3 router/e253_handoff.py $S/input.kicad_pcb runs/builder/e250/DE_F/litseq_fixed.kicad_pcb \
    runs/builder/e250/DE_F/plain_input.kicad_pcb $W/$m/input.kicad_pcb $m
done
mkdir -p $W/v
cp $S/input.kicad_pcb $S/input.kicad_pro $W/v/ 2>/dev/null
cp $S/input.kicad_dru $W/v/ 2>/dev/null
# DRC: start board vs grafted board
for d in v fix; do
  tools/kicad-cli pcb drc --format json --severity-error --output $W/$d/drc_in.json $W/$d/input.kicad_pcb >/dev/null 2>&1
done
python3 - <<'PY'
import json
from collections import Counter
for d in ("v", "fix"):
    j = json.load(open(f"runs/builder/e253/{d}/drc_in.json"))
    print(d, dict(Counter(v["type"] for v in j["violations"])), len(j.get("unconnected_items", [])))
PY
