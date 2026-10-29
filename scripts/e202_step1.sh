#!/bin/sh
cd /home/advait/pcb-sandbox
S=runs/structure-freeze/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB
mkdir -p runs/builder/e202/step1/in
for e in kicad_pcb kicad_pro kicad_dru; do cp $S/input.$e runs/builder/e202/step1/in/; done
uv run python router/escape/e202_movable.py runs/builder/e202/step1/in/input.kicad_pcb runs/builder/e202/step1 2>&1 | tail -5 | cut -c1-1800
