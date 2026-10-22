import subprocess
P = "pcbench__"
G = [["mppt-2420-hc_mppt-2420-hc", "pwm-2420-lus_pwm-2420-lus", "hm-mod-rpi-rtc_hm-mod-rpi-rtc"],
     ["wavegen_waveform-generator", "nunchuk_rf_hw_NunchukRF_V3", "ponchoeduciaaiot_ponchoeduciaaiot"],
     ["kitspace_BalthazarKeyboard3-keycaps", "Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4",
      "OpenHardwareExG_Shield_OpenHardwareExG_Shield"]]
for i, g in enumerate(G):
    subprocess.Popen(["python3", "runs/builder/pcb-bcw0/step5_pour.py"] + [P + x for x in g],
                     stdout=open(f"runs/builder/pcb-bcw0/step5_log{i}.txt", "w"), stderr=subprocess.STDOUT,
                     start_new_session=True)
