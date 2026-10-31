#!/usr/bin/env bash
# E258: route the stand-in input of each given board tag with Router v40 flags (budget 600 s each, seed 0).
cd "$(dirname "$0")/.."
for tag in "$@"; do
  d=runs/builder/e258/$tag
  PCB_STAGES=1 uv run python -m router.fr_keepout $d/input.kicad_pcb $d/out.kicad_pcb 600 0 \
    --grid-net-width --reroute-net-width --mask-clearance --grid-rules --fr-ripup --grid-legal \
    --dangling-clean --power-pour-after --retry-left > $d/run.log 2>&1
  echo "$tag done $?"
done
