#!/bin/bash
# E332: lay (lane_ribbon_lay, 570 s cap) + extract trunk plan to data/trunks-trial, top-8 boards by lost mm (no Aleste).
cd /home/advait/pcb-sandbox
for B in kitspace_Control_20Board karabas-nano_karabas-nano-revB srambo_1_srambo_1 tiny-8088_Computer wavegen_waveform-generator Thremal-Printer_thermal_printer nunchuk_rf_hw_NunchukRF_V3 74Logic_SA_ADC_SA-ADC; do
  F=pcbench__$B; S=runs/structure-freeze/dev-v2-rs2/$F; O=runs/builder/e332/$B
  mkdir -p $O
  for e in kicad_pcb kicad_pro kicad_dru; do cp $S/input.$e $O/input.$e 2>/dev/null; done
  s=$(date +%s)
  E318_SHORT=1 nice -n 10 timeout 570 /usr/bin/python3 -m router.fr_keepout.lane_ribbon_lay $O/input.kicad_pcb $O/lay.kicad_pcb > $O/lay.json 2> $O/lay.err
  echo "$B lay exit $? s $(( $(date +%s) - s ))" >> runs/builder/e332/times.txt
  /usr/bin/python3 -m router.fr_keepout.trunk_fix extract $O/lay.kicad_pcb $O/kept.json $O/kept.kicad_pcb > $O/extract.out 2>&1
done
echo done >> runs/builder/e332/times.txt
