#!/bin/bash
# E403 s1: run the pad-clear count on every board that has a bundles file
cd /home/advait/pcb-sandbox
for f in runs/builder/e332/pcbench__*.bundles.json; do
  b=$(basename "$f" .bundles.json)
  [ -d data/boards/$b ] || continue
  timeout 700 /usr/bin/python3 scripts/e403_count.py "$b" > /dev/null 2>runs/builder/e403/$b.err || echo "fail $b"
done
echo done
