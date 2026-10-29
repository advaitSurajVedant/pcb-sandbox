#!/bin/sh
# E214 fast loop: trunk.py on karabas (k) or P8000 (p). usage: e214_run.sh k|p <tag> [trunk.py flags]
W=$1; T=$2; shift; shift
E=runs/builder/e209
O=runs/builder/e214
mkdir -p $O
if [ "$W" = k ]; then
  D=$E/pcbench__karabas-nano_karabas-nano-revB; IN=$E/rib/input.kicad_pcb
else
  D=$E/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator; IN=runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb
fi
/usr/bin/python3 router/core/trunk.py $IN $D/plan.json $O/$T.kicad_pcb $O/$T.json "$@" 2>&1 | tail -3 | cut -c1-600
/usr/bin/python3 - $O/$T.json <<'P'
import json,sys,collections
r=json.load(open(sys.argv[1]))
print(' '.join('%d/%d' % (b['laid'], b['wires']) for b in r['bundles']))
print(dict(collections.Counter(x[1] for b in r['bundles'] for x in b['fails'])), 'fallbacks', sum(1 for b in r['bundles'] if 'fallback' in b), 'trunk_mm', round(sum(b.get('trunk_mm',0) for b in r['bundles'])), 'ends_mm', round(sum(b.get('ends_mm',0) for b in r['bundles'])))
P
