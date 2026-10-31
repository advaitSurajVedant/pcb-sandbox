#!/usr/bin/env bash
# E261: build the 5 stand-in inputs with searched stubs. usage: e261_build_all.sh [paint factor]
cd "$(dirname "$0")/.."
f=${1:-0.8}
for t in srambo_1_srambo_1 kitspace_Control_20Board wavegen_waveform-generator Thremal-Printer_thermal_printer tiny-8088_Computer; do
  python3 scripts/e261_build.py $t $f 2>&1 | tail -1 | cut -c1-400
done
