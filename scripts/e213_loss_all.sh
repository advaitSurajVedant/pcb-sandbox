#!/bin/sh
# E213: loss tables for the final guided boards (karabas kC, P8000 pW)
E=runs/builder/e209
O=runs/builder/e213
uv run python scripts/e213_loss.py kC $E/rib/input.kicad_pcb $O/kC.kicad_pcb runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb $E/pcbench__karabas-nano_karabas-nano-revB/plan.json $O/loss.json | cut -c1-1000
P=runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb
uv run python scripts/e213_loss.py pW $P $O/pW.kicad_pcb runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb $E/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/plan.json $O/loss_p8000.json | cut -c1-1000
