#!/bin/sh
O=runs/builder/e214
IK=runs/builder/e209/rib/input.kicad_pcb
IP=runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb
uv run python scripts/e214_tab.py k kB2 > $O/p1b/kB2.tab 2>&1 &
uv run python scripts/e214_tab.py p pB1 > $O/p1b/pB1.tab 2>&1 &
uv run python scripts/e214_drc.py $O/kB2.kicad_pcb $IK > $O/p1b/kB2.drc 2>&1 &
uv run python scripts/e214_drc.py $O/pB1.kicad_pcb $IP > $O/p1b/pB1.drc 2>&1 &
wait
