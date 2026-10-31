#!/usr/bin/env bash
# E264 step 1: srambo then Control (foreground). usage: e264_all.sh [fr budget s]
cd "$(dirname "$0")/.."
for t in srambo_1_srambo_1 kitspace_Control_20Board; do
  timeout 280 python3 scripts/e264_run.py $t ${1:-60} 99 2>&1 | grep -v "Debug\|leak" | tail -2
done
python3 scripts/e264_table.py
