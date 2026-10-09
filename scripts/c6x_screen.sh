#!/usr/bin/env bash
# 4 shards in parallel on CPUs 8-15,24-31, each stops after $1 seconds (default 480); rerun to resume.
cd "$(dirname "$0")/.." || exit 1
for s in 0 1 2 3; do
  taskset -c 8-15,24-31 uv run python scripts/c6x_screen.py "$s" 4 "${1:-480}" &
done
wait
wc -l runs/builder/c6x/screen.jsonl
