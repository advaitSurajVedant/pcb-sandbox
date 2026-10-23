#!/bin/bash
export PYTHONHASHSEED=0
cd /home/advait/pcb-sandbox
D=runs/builder/bundle-core/step11/same_now
for b in pcbench__4_digit_hex_display_4_digit_display pcbench__NiMH-Charger_NiMH_Charger; do
  mkdir -p $D/$b
  /usr/bin/python3 -m router.bundle_core runs/suites/dev-v2/$b/input.kicad_pcb $D/$b/core_stage.kicad_pcb 600 0 --core-only >/dev/null 2>&1
done
sed -e 's#step8/same_{k}#step{k}#' scripts/bcvs8_geom.py > scripts/bcvs11_geom.py
python3 scripts/bcvs11_geom.py 8/same_after 11/same_now
