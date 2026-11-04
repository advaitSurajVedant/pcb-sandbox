#!/bin/bash
# E339 step 1: arms M R N on the six small boards, sequential. Output lines in runs/builder/e339/step1/all.jsonl
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e339/step1
for b in pwm karabas exg balth 120 pslab; do
  for a in M R N; do
    uv run python scripts/e339_run.py $b $a 2.0 200 >> runs/builder/e339/step1/all.jsonl 2> runs/builder/e339/step1/err-$b-$a.log
  done
done
echo done >> runs/builder/e339/step1/all.jsonl
