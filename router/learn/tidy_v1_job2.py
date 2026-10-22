"""pcb-cjgt step 7 (informational): tidy-small-v1 ON run with the fixed gate, on the 11 boards the first gate skipped + 2 controls."""
import runpy
import sys
B = ["kitspace_PIS", "RASPMINI_RASPmini", "kitspace_tt_nano_HAT_b1", "mechkeys_isp", "kitspace_RPi_shield",
     "USBtin_USBtin", "ESPLux_Board", "NiMH-Charger_NiMH_Charger", "esp-leipa_esp-12",
     "nRF24breakoutBoard_nRF24-breakout", "hm-mod-rpi-rtc_hm-mod-rpi-rtc",
     "Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4", "AVR-ZIF-Programmer_AVR-ZIF-Prog"]
sys.argv = ["tidy_v1_run.py", "runs/builder/tidy-small-v1/step7/on", "1000", "560", *B]
runpy.run_path("scripts/tidy_v1_run.py", run_name="__main__")
