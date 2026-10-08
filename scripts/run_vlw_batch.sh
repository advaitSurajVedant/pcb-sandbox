#!/bin/sh
# usage: run_vlw_batch.sh N  -> process batch N (1-based) of runs/tmp/batches.txt (resumable via vlw-progress.jsonl)
cd "$(dirname "$0")/.." && exec timeout 560 uv run python scripts/build_boardset.py --source runs/tmp --repos "$(sed -n "${1}p" runs/tmp/batches.txt)"
