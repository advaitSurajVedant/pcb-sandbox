#!/bin/bash
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e156r
for b in ExG P8000 Aleste; do
  PCB_LEGALIZE_SEGMENTS=0 timeout 500 uv run python scripts/e156_replay.py $b off > runs/builder/e156r/$b-off.log 2>&1 &
  PCB_LEGALIZE_SEGMENTS=1 timeout 500 uv run python scripts/e156_replay.py $b seg > runs/builder/e156r/$b-seg.log 2>&1 &
done
wait
tail -qn 2 runs/builder/e156r/*.log | cut -c1-700
