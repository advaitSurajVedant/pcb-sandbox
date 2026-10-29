#!/bin/sh
rm -f runs/builder/e214/p1d/sliv.out
IP=runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
  /usr/bin/python3 scripts/e214_sliv.py runs/builder/e214/pD1.kicad_pcb $IP runs/builder/e214/pD1.json $i >/dev/null 2>&1
done
cat runs/builder/e214/p1d/sliv.out
