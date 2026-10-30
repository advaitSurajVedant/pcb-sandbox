#!/bin/bash
cd /home/advait/pcb-sandbox
for b in kitspace_Control_20Board wavegen_waveform-generator Thremal-Printer_thermal_printer 74Logic_SA_ADC_SA-ADC kitspace_ss_relay tiny-8088_Computer srambo_1_srambo_1; do
  /usr/bin/python3 scripts/e225_a2.py $b > runs/builder/e225/A2_$b.log 2>&1
done
echo done > runs/builder/e225/A2_done
