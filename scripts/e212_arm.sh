#!/bin/sh
# E212 step 3: one arm, one board, all measures into runs/builder/e212/use/<w>_arm<a>.*  usage: e212_arm.sh k|p <arm>
W=$1; A=$2; T=${W}_arm${A}; O=runs/builder/e214; U=runs/builder/e212/use; mkdir -p $U
E=runs/builder/e209
if [ "$W" = k ]; then
  IN=$E/rib/input.kicad_pcb; DES=runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb
else
  IN=runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb; DES=runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb
fi
sh scripts/e212_use.sh $W $A > $U/$T.run.txt 2>&1
uv run python tools/autopsy.py board $O/$T.kicad_pcb --input $IN > $U/$T.autopsy.txt 2>&1
uv run python tools/autopsy.py bundles $IN --routed $O/$T.kicad_pcb --designer $DES > $U/$T.bundles.txt 2>&1
/usr/bin/python3 scripts/e214_drc.py $O/$T.kicad_pcb $IN > $U/$T.drc.txt 2>&1
head -c 300 $U/$T.run.txt; echo; tail -c 600 $U/$T.autopsy.txt; echo; tail -c 500 $U/$T.bundles.txt; echo; cat $U/$T.drc.txt | cut -c1-300
