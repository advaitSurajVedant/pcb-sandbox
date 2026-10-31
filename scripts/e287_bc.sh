#!/bin/sh
# E287 step 3 B (6 big pool boards) + C (P8000, PSLab, karabas-nano), 2 workers.
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e287
printf '%s\n' rfidBoard_POE FaradayRF-Hardware_Faraday PiBook_pibook timecircuits-hardware_BTTF-TimeCircuits Board-RZA1L_BoardRZA1 KiCad-Library_Teensy_test_layout karabas-nano_karabas-nano-revB P8000_WDC_Emulator_P8000_WDC_Emulator kitspace_PSLab | xargs -P2 -I{} sh -c 'timeout 1500 uv run python scripts/e287_label.py {} --force > runs/builder/e287/bc_{}.out 2>&1'
