#!/bin/bash
cd /home/advait/pcb-sandbox
for b in pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator pcbench__srambo_1_srambo_1 pcbench__tiny-8088_Computer pcbench__kitspace_Control_20Board; do
  timeout 800 /usr/bin/python3 scripts/e403_plan.py $b 2>&1 | tail -2 | cut -c1-300
done
