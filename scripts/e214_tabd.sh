#!/bin/sh
# usage: e214_tabd.sh <tag-suffix e.g. D1>
S=${1:-D1}
O=runs/builder/e214
IK=runs/builder/e209/rib/input.kicad_pcb
IP=runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb
mkdir -p $O/p1d
uv run python scripts/e214_tab.py k k$S > $O/p1d/k$S.tab 2>&1
uv run python scripts/e214_tab.py p p$S > $O/p1d/p$S.tab 2>&1
uv run python scripts/e214_drc.py $O/k$S.kicad_pcb $IK > $O/p1d/k$S.drc 2>&1
uv run python scripts/e214_drc.py $O/p$S.kicad_pcb $IP > $O/p1d/p$S.drc 2>&1
