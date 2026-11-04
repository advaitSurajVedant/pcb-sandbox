#!/bin/bash
# E339 step 1 remainder: usage e339_rest.sh "balth N" "120 M" ...
cd /home/advait/pcb-sandbox
for x in "$@"; do
  set -- $x
  timeout 280 uv run python scripts/e339_run.py $1 $2 2.0 150 >> runs/builder/e339/step1/all.jsonl 2> runs/builder/e339/step1/err-$1-$2.log
done
wc -l runs/builder/e339/step1/all.jsonl
