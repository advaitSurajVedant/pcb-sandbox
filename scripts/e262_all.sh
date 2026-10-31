#!/bin/sh
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e262
for b in OpenHardwareExG P8000 PSLab 120-channel Aleste; do
  timeout 1500 uv run python scripts/e262_diag.py $b > runs/builder/e262/log_$b.txt 2>&1 &
done
wait
