#!/usr/bin/env bash
# pcb-7rus part 2 (informational): v34 command + --fr-via-cost 200 on 2 small boards, 300 s each, in parallel
S=runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2
O=runs/builder/pcb-7rus/part2
for b in RASPMINI_RASPmini kitspace_PIS; do
  mkdir -p "$O/$b"
  cp "$S/pcbench__$b/s0/input.kicad_pcb" "$S/pcbench__$b/s0/input.kicad_pro" "$S/pcbench__$b/s0/input.kicad_dru" "$O/$b/"
  uv run python -m router.fr_keepout "$O/$b/input.kicad_pcb" "$O/$b/routed.kicad_pcb" 300 0 --grid-net-width --reroute-net-width --mask-clearance --grid-rules --fr-ripup --grid-legal --fr-via-cost 200 > "$O/$b/run.log" 2>&1 &
done
wait
ls $O/*/routed.kicad_pcb
