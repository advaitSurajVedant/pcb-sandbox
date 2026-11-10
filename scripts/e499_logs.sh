#!/bin/bash
cd /home/advait/pcb-sandbox/runs/eval || exit 1
for c in 1 2 3; do
  d="fr-keepout@v65-e14-c$c/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0"
  echo "== c$c"
  wc -l "$d/candidate.log"
  tail -n 8 "$d/candidate.log" | cut -c1-220
  head -c 300 "$d/cpu.json"; echo
  ls -l --time-style=full-iso "$d" "$d/fr-work" | awk '{print $6,$7,$9}' | head -20
done
