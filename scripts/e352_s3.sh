#!/bin/sh
cd /home/advait/pcb-sandbox
uv run python scripts/e352_split.py SR > runs/builder/e352/split3_SR.log 2>&1
grep "side-by-side pooled" runs/builder/e352/split3_SR.log
uv run python scripts/e352_table.py SF SR > runs/builder/e352/table3.txt 2>&1
