#!/bin/sh
cd /home/advait/pcb-sandbox
PCB_E448=1 PCB_E453=1 python3 scripts/e453_s1.py karabas-nano e453 > runs/builder/e453/e453.log 2>&1
tail -c 1200 runs/builder/e453/e453.log
