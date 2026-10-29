#!/bin/sh
O=runs/builder/e214
IP=runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb
uv run python scripts/e214_tab.py p pC1 > $O/p1c/pC1.tab 2>&1
tail -1 $O/p1c/pC1.tab | cut -c1-500
uv run python scripts/e214_drc.py $O/pC1.kicad_pcb $IP 2>&1 | tail -3
