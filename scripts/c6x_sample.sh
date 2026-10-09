#!/usr/bin/env bash
# routes the boards in runs/builder/c6x/todo.txt, 4 at once on CPUs 8-15,24-31. Build todo.txt with c6x_todo.py (resumable).
cd "$(dirname "$0")/.." || exit 1
xargs -a runs/builder/c6x/todo.txt -P 4 -n 1 sh -c 'taskset -c 8-15,24-31 uv run python scripts/c6x_route.py "$0" '"${1:-300}"
wc -l runs/builder/c6x/sample.jsonl
