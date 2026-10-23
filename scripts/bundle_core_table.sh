#!/bin/sh
# usage: scripts/bundle_core_table.sh <out_rows_file>   runs the step-1 script on the 10 small/medium boards
cd /home/advait/pcb-sandbox
exec taskset -c 0-7,16-23 /usr/bin/python3 scripts/bundle_core_step1.py \
  pcbench__ESPLux_Board pcbench__NiMH-Charger_NiMH_Charger pcbench__PCB_serie_led_strip \
  pcbench__RASPMINI_RASPmini pcbench__Neptune-Hardware_DataAcquisitionBoard \
  pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog pcbench__NRC2016_usb_sio pcbench__ThinkerShield_ThinkerShield \
  pcbench__bypass_crossmix_bypass_crossmix pcbench__4_digit_hex_display_4_digit_display > "$1" 2>&1
