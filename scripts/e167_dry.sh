#!/bin/sh
cd /home/advait/pcb-sandbox
for b in 1Bitsy_1bitsy Apple-M0110-BT_Apple_M0110 BMS-bq76940_EvaluationsBoard; do
  uv run python scripts/e167_data.py run $b > runs/builder/e167/dry_$b.out 2>&1 &
done
wait
