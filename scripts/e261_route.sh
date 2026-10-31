#!/usr/bin/env bash
# E261: route one board tag's stand-in input with Router v40 flags (budget 360 s, seed 0). usage: e261_route.sh <tag> [dir]
cd "$(dirname "$0")/.."
tag=$1
d=runs/builder/e261/$tag
PCB_STAGES=0 uv run python -m router.fr_keepout $d/input.kicad_pcb $d/out.kicad_pcb 360 0 \
  --grid-net-width --reroute-net-width --mask-clearance --grid-rules --fr-ripup --grid-legal \
  --dangling-clean --power-pour-after --retry-left > $d/run.log 2>&1
echo "$tag done $?"
