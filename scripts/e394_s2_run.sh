#!/bin/sh
cd /home/advait/pcb-sandbox
for b in karabas-nano_karabas-nano-revB Aleste-520EX_aleste; do
  d=runs/builder/e394/s2/work/$b
  echo "== $b"
  uv run python tools/autopsy.py bundles $d/input.kicad_pcb --routed $d/routed.kicad_pcb --designer runs/fixtures/$b/raw.kicad_pcb --json runs/builder/e394/s2/bundles-$b.json 2>&1 | tail -6 | cut -c1-300
  grep -i -E 'trunk|0-pass|start count|credit' $d/log.txt | head -6 | cut -c1-220
  grep -h -i -E 'unrouted|incomplete' $d/fr-work/freerouting.log | head -2 | cut -c1-200
  cat trace 2>/dev/null
  cat $d/stages/trace.jsonl | cut -c1-120
done
