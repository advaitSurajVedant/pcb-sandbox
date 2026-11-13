#!/bin/sh
# usage: e528_drc.sh <pcb> <out.json>
tools/kicad-cli pcb drc --format json --severity-error --output "$2" "$1" >/dev/null 2>&1
python3 -c "import json,sys,collections;d=json.load(open(sys.argv[1]));print(len(d['violations']),dict(collections.Counter(v['type'] for v in d['violations'])))" "$2"
