#!/bin/bash
# before/after sha check on boards finishing before the deadline: $1=tag ; "before" swaps in HEAD's stubs.py
export PYTHONHASHSEED=0
cd /home/advait/pcb-sandbox
S=router/bundle_core/stubs.py
N=runs/builder/bundle-core/step8/stubs_new.py
if [ "$1" = before ]; then git show HEAD:$S > $S; fi
D=runs/builder/bundle-core/step8/same_$1
for b in pcbench__4_digit_hex_display_4_digit_display pcbench__NiMH-Charger_NiMH_Charger; do
  mkdir -p $D/$b
  /usr/bin/python3 -m router.bundle_core runs/suites/dev-v2/$b/input.kicad_pcb $D/$b/core_stage.kicad_pcb 600 0 --core-only >/dev/null 2>&1
done
if [ "$1" = before ]; then cp $N $S; fi
python3 scripts/bcvs8_geom.py
