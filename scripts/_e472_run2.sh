#!/bin/sh
# usage: _e472_run2.sh <a|b|c>
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e472/s2_$1
E472_ROW=$1 timeout 550 /usr/bin/python3 scripts/e472_s2.py > runs/builder/e472/log2_$1.txt 2>&1
echo exit $?
grep -v Debug runs/builder/e472/log2_$1.txt | grep -v "^A5 \|^U1\.\|^U2\.\|^C26\|^.sides" | tail -14 | cut -c1-250
