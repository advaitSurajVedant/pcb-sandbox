#!/bin/sh
cd /home/advait/pcb-sandbox
export E472_DIAG=1
timeout 580 /usr/bin/python3 scripts/e472_s1.py > runs/builder/e472/log_diag.txt 2>&1
grep "^RULEAREA\|^OBST" runs/builder/e472/log_diag.txt | cut -c1-330
