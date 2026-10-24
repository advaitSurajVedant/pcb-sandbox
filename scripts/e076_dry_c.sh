#!/bin/sh
cd /home/advait/pcb-sandbox
B="pcbench__Aleste-520EX_aleste,TMC261-stepstick"
M=/home/advait/pcb-sandbox/runs/builder/e076/train/t1/model.pt
uv run python router/e074_route.py --core-only --boards "$B" --tag e076dry_np --budget 300 2>&1 | tail -3
uv run python router/e074_route.py --core-only --boards "$B" --tag e076dry_p --budget 300 --prior "$M" --w 1.0 2>&1 | tail -3
