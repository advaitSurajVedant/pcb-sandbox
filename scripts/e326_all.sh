#!/bin/bash
# usage: e326_all.sh <phase>  (lay|trunk|drc) over the 4 boards left
cd /home/advait/pcb-sandbox
PH=$1
for p in "ch120 pcbench__kitspace_120-channel-test-board" "karabas pcbench__karabas-nano_karabas-nano-revB" "p8000 pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator" "exg pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield"; do
  set -- $p
  bash scripts/e326_run.sh $1 $2 $PH
  echo "== $1 $(tail -1 runs/builder/e326/$1/time.txt 2>/dev/null)"
  if [ "$PH" = lay ]; then
    /usr/bin/python3 -c "
import json,collections;d=json.load(open('runs/builder/e326/$1/lanes.json'));print(d['wires'],d['laid'],len(d['groups']),dict(collections.Counter((str(g.get('laid')),g.get('why')) for g in d['groups'])))"
  fi
done
