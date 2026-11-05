#!/bin/sh
for b in aleste karabas p8000; do
  uv run python router/e381_corridor.py --board $b --out runs/builder/e381/$b --plan-only 2>&1 | tail -3
  python3 -c "import json,sys;d=json.load(open('runs/builder/e381/'+sys.argv[1]+'/arm.json'));print(sys.argv[1],{k:v for k,v in d.items() if 'bus' in k or 'trunk' in k})" $b
done
