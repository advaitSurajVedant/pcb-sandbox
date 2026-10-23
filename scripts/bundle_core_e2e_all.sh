#!/bin/sh
# end-to-end core + v40 hand-off on the 10 small/medium boards; rows in runs/builder/bundle-core/step2/e2e_rows.txt
cd /home/advait/pcb-sandbox
for b in ESPLux_Board NiMH-Charger_NiMH_Charger PCB_serie_led_strip RASPMINI_RASPmini \
  Neptune-Hardware_DataAcquisitionBoard AVR-ZIF-Programmer_AVR-ZIF-Prog NRC2016_usb_sio \
  ThinkerShield_ThinkerShield bypass_crossmix_bypass_crossmix 4_digit_hex_display_4_digit_display; do
  taskset -c 0-7,16-23 python3 scripts/bundle_core_e2e.py pcbench__$b 300 >> runs/builder/bundle-core/step2/e2e_rows.txt 2>&1
done
echo DONE >> runs/builder/bundle-core/step2/e2e_rows.txt
