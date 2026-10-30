#!/bin/sh
# E220: usage e220_run.sh k|p <arm R|O|X0|X1>   (R = today's plan, --r 1; others: plan json with corridors, --r 1)
W=$1; ARM=$2
E=runs/builder/e209
O=runs/builder/e220
mkdir -p $O
if [ "$W" = k ]; then
  D=$E/pcbench__karabas-nano_karabas-nano-revB; IN=$E/rib/input.kicad_pcb
else
  D=$E/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator; IN=runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb
fi
PJ=$O/${W}_$ARM.json
if [ "$ARM" = R ]; then PJ=$D/plan.json; fi
T=${W}_$ARM
/usr/bin/python3 router/core/trunk.py $IN $PJ $O/$T.kicad_pcb $O/${T}_rep.json --inner 1 --r 1 2>&1 | tail -1 | cut -c1-300
/usr/bin/python3 scripts/e219_sum.py $O/${T}_rep.json
tools/kicad-cli pcb drc --severity-error --format json -o $O/$T.drc.json $O/$T.kicad_pcb >/dev/null 2>&1
/usr/bin/python3 -c "
import json
d=json.load(open('$O/$T.drc.json'));print('DRC errors',len(d['violations']))"
