#!/bin/sh
cd /home/advait/pcb-sandbox
timeout 240 uv run python scripts/e181_launch.py e181p 74Logic_SA_ADC_SA-ADC 1 > runs/builder/e181/dry.out 2>&1
ls runs/e143/e181-e181p/*/ runs/e143/e181-e181p/*/rules-in
grep -iE "e161|plan|e136" runs/e143/e181-e181p/*/err.log | head -8
