#!/bin/sh
for b in pcbench__kitspace_120-channel-test-board pcbench__kitspace_PSLab; do
  mkdir -p runs/e080/$b
  uv run python -m router.plan.layer_split data/boards/$b/input.kicad_pcb runs/e080/$b/layer_split.json 2>&1 | tail -3
done
