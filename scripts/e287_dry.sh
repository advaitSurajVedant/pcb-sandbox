#!/bin/sh
# E287 step 1 dry run: 6 boards, 2 workers.
cd /home/advait/pcb-sandbox
python3 -c "import json;print('\n'.join(n for n,c in json.load(open('runs/builder/e287/pick.json'))))" | xargs -P2 -I{} sh -c 'timeout 900 uv run python scripts/e287_label.py {} --force > runs/builder/e287/dry_{}.out 2>&1'
tail -qn 1 runs/builder/e287/dry_*.out > runs/builder/e287/dry_all.txt
