#!/bin/sh
# E213 fast loop: guided.py on karabas from the saved E209 plan. usage: e213_run.sh <tag> [guided.py flags]
T=$1; shift
D=runs/builder/e209/pcbench__karabas-nano_karabas-nano-revB
IN=runs/builder/e209/rib/input.kicad_pcb
O=runs/builder/e213
/usr/bin/python3 router/core/guided.py $IN $D/plan.json $O/$T.kicad_pcb $O/$T.json "$@" | tail -1
/usr/bin/python3 - $O/$T.json <<'P'
import json,sys,collections
r=json.load(open(sys.argv[1]))
print(' '.join('%d/%d' % (b['laid'], b['wires']) for b in r['bundles']))
c=collections.Counter()
for b in r['bundles']:
    for x in b['fails']: c[x[1]] += 1
print(dict(c))
P
