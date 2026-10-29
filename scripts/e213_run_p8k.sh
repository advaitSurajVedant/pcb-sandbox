#!/bin/sh
# E213 fast loop on P8000 (E209's re-plan). usage: e213_run_p8k.sh <tag> [guided.py flags]
T=$1; shift
P=runs/builder/e209/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator
IN=runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb
O=runs/builder/e213
/usr/bin/python3 router/core/guided.py $IN $P/plan.json $O/$T.kicad_pcb $O/$T.json "$@" | tail -1
/usr/bin/python3 - $O/$T.json <<'Q'
import json,sys,collections
r=json.load(open(sys.argv[1]))
print(' '.join('%d/%d' % (b['laid'], b['wires']) for b in r['bundles']))
print(dict(collections.Counter(x[1] for b in r['bundles'] for x in b['fails'])), dict(collections.Counter(x[2] for b in r['bundles'] for x in b['fails'] if len(x) > 2 and isinstance(x[2], str))))
Q
