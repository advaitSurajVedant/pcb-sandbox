#!/bin/sh
cd /home/advait/pcb-sandbox
for b in OpenHardwareExG_Shield_OpenHardwareExG_Shield kitspace_BalthazarKeyboard3-keycaps; do
  echo "== $b"
  uv run python scripts/e143_measure.py pcbench__$b runs/builder/e143/m_$b.json 2>&1 | tail -12
done
