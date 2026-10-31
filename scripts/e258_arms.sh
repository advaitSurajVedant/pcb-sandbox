#!/usr/bin/env bash
# E258 step 4: both arms for 5 boards in parallel (foreground, <= 10 procs).
cd "$(dirname "$0")/.."
for t in srambo_1_srambo_1 kitspace_Control_20Board wavegen_waveform-generator Thremal-Printer_thermal_printer tiny-8088_Computer; do
  python3 scripts/e258_route.py $t &
  python3 scripts/e258_ctl.py $t pcbench__$t &
done
wait
