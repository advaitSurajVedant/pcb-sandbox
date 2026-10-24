#!/bin/sh
B="AVR-ZIF-Programmer_AVR-ZIF-Prog ESPLux_Board NiMH-Charger_NiMH_Charger PCB_serie_led_strip Neptune-Hardware_DataAcquisitionBoard RASPMINI_RASPmini bypass_crossmix_bypass_crossmix NRC2016_usb_sio ThinkerShield_ThinkerShield"
cd /home/advait/pcb-sandbox
scripts/e061_e2e_on.sh e061/on $B
scripts/e061_e2e_off.sh e061/off $B
