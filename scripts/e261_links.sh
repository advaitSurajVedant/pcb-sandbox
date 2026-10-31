#!/usr/bin/env bash
cd "$(dirname "$0")/.."
for t in srambo_1_srambo_1 kitspace_Control_20Board wavegen_waveform-generator Thremal-Printer_thermal_printer tiny-8088_Computer; do
  mkdir -p runs/builder/e261/$t
  [ -e runs/builder/e261/$t/ctl ] || ln -s "$(pwd)/runs/builder/e258/$t/ctl" runs/builder/e261/$t/ctl
done
