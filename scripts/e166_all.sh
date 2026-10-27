#!/bin/bash
mkdir -p runs/builder/e166
for b in ExG P8000; do
  for a in A B C; do
    uv run python scripts/e166_arm.py $b $a > runs/builder/e166/$b-$a.out 2>&1 &
  done
done
wait
tail -qn 1 runs/builder/e166/*.out | cut -c1-300
grep -c "Optimization stage started" runs/builder/e166/*/work/freerouting.log
