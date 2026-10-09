#!/bin/sh
# pcb-0m7: quick suite (10 boards in parallel, ~5 min). usage: scripts/quick.sh [outdir] [-- command ...]
# One line per board, then a summary line. Informational only.
out=${1:-runs/builder/quick/latest}
[ $# -gt 0 ] && shift
cd "$(dirname "$0")/.." && exec uv run python scripts/quick_run.py "$out" "$@"
