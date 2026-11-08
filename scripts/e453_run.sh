#!/bin/sh
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e453
PCB_E448=1 python3 scripts/e453_s1.py karabas-nano base > runs/builder/e453/base.log 2>&1
PCB_E448=1 PCB_E453=1 python3 scripts/e453_s1.py karabas-nano e453 > runs/builder/e453/e453.log 2>&1
