#!/bin/sh
# E218: DRC error types of core outputs. usage: e218_drc.sh tag...
for t in "$@"; do
  F=runs/builder/e214/$t
  tools/kicad-cli pcb drc --severity-error --format json -o $F.drc.json $F.kicad_pcb >/dev/null 2>&1
  python3 -c "
import json,collections
d=json.load(open('$F.drc.json'))
print('$t',dict(collections.Counter(v['type'] for v in d['violations'])))"
done
