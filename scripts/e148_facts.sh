#!/bin/bash
# E148: print board summaries (head) for the five boards
cd /home/advait/pcb-sandbox
for n in kitspace_PSLab kitspace_120-channel-test-board karabas-nano_karabas-nano-revB Aleste-520EX_aleste OpenHardwareExG_Shield_OpenHardwareExG_Shield; do
  echo "== $n"
  python3 tools/board_summary.py "$HOME/pcb-data/pcbench/$n/unrouted.kicad_pcb" | head -14
done
