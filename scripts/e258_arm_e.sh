#!/usr/bin/env bash
# E258 step 4 variant: E258 arm only (control already run), 5 boards in parallel, foreground.
cd "$(dirname "$0")/.."
bash scripts/e258_build_all.sh 2>&1 | cut -c1-250
for t in srambo_1_srambo_1 kitspace_Control_20Board wavegen_waveform-generator Thremal-Printer_thermal_printer tiny-8088_Computer; do
  python3 scripts/e258_route.py $t &
done
wait
