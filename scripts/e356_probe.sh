#!/bin/sh
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e356
python3 router/e356_run.py --boards Aleste-520EX_aleste 2>&1 | tail -3
tail -1 runs/builder/e356/lay/rows.jsonl | cut -c1-300
grep -c d356 runs/builder/e356/lay/work/*/*/legs348.jsonl
