#!/bin/bash
# E088: DRC of the core-only copper (arm3 input) per board: error types. Core lays on stripped board, so unconnected is expected.
cd /home/advait/pcb-sandbox
for b in clock_cb2 bobc_matrix_clock kitspace_120-channel-test-board; do
  tools/kicad-cli pcb drc --format json --severity-error -o runs/builder/e088/$b.drc.json runs/builder/e088/$b/arm3/input.kicad_pcb >/dev/null 2>&1
  python3 - "$b" <<'E'
import json, collections, sys
b = sys.argv[1]
d = json.load(open(f"runs/builder/e088/{b}.drc.json"))
print(b, dict(collections.Counter(v["type"] for v in d["violations"])))
E
done
/usr/bin/python3 -c "import sys; sys.path.insert(0, '.'); import router.e077_ceiling as E; print('import ok')" 2>&1 | tail -1
