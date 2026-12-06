#!/bin/sh
# E577 step 3: v74 on epapercard with the 3 Edge.Cuts gaps closed (runs/e577/closed/), one core, 480 s.
cd "$(dirname "$0")/.." || exit 1
D=runs/e577/closed
mkdir -p $D/out
exec taskset -c 31 uv run python -m router.fr_keepout.v74 $D/input.kicad_pcb $D/out/routed.kicad_pcb 480 0 \
  --grid-net-width --reroute-net-width --mask-clearance --grid-rules --fr-ripup --grid-legal --dangling-clean \
  --power-pour-after --retry-left > $D/stdout.txt 2> $D/stderr.txt
