#!/usr/bin/env bash
cd "$(dirname "$0")/.."
for b in pcbench__srambo_1_srambo_1 pcbench__kitspace_Control_20Board pcbench__wavegen_waveform-generator pcbench__Thremal-Printer_thermal_printer pcbench__tiny-8088_Computer; do
  python3 scripts/e258_build.py "$b" 2>&1 | tail -3
done
