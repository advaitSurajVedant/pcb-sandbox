#!/bin/sh
# E565 smoke: v73 on two small boards in parallel, 400 s budget each.
cd /home/advait/pcb-sandbox || exit 1
for b in srambo_1_srambo_1 tiny-8088_Computer; do
  d=runs/builder/e565/smoke/$b
  mkdir -p "$d"
  uv run python -m router.fr_keepout.v73 "data/boards/pcbench__$b/input.kicad_pcb" "$d/out.kicad_pcb" 400 0 > "$d/log.txt" 2> "$d/err.txt" &
done
wait
