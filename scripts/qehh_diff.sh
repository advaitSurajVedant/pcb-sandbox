#!/bin/bash
# stored-file diff of e9 vs e10 inputs for the 4 boards (no routing)
cd /home/advait/pcb-sandbox/runs/eval || exit 1
for b in hm-mod-rpi-rtc_hm-mod-rpi-rtc nunchuk_rf_hw_NunchukRF_V3 ponchoeduciaaiot_ponchoeduciaaiot wavegen_waveform-generator; do
  a=fr-keepout@v34-e9-r1/dev-v2-rs/pcbench__$b/s0
  c=fr-keepout@v34-e10-r1/dev-v2-rs2/pcbench__$b/s0
  echo "== $b"
  diff $a/input.kicad_dru $c/input.kicad_dru | head -n 6
  cmp $a/input.kicad_pcb $c/input.kicad_pcb
  grep -iE "timeout|budget" $a/candidate.log | head -n 2
  grep -iE "timeout|budget" $c/candidate.log | head -n 2
done 2>&1 | head -n 60
