#!/usr/bin/env bash
# E579: wrapper DSNs (as the v74 wrapper builds them) for 3 boards -> runs/e579/<board>/wrapper.dsn
R=/home/advait/pcb-sandbox
cd $R
for b in kitspace_PSLab kitspace_120-channel-test-board P8000_WDC_Emulator_P8000_WDC_Emulator; do
  mkdir -p runs/e579/$b
  timeout 300 python3 scripts/e577_wrap.py /home/advait/pcb-data/pcbench/$b/unrouted.kicad_pcb runs/e579/$b 2>&1 | tail -c 200
done
