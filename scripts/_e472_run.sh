#!/bin/sh
cd /home/advait/pcb-sandbox
timeout 580 /usr/bin/python3 scripts/e472_s1.py > runs/builder/e472/log.txt 2>&1
grep -v Debug runs/builder/e472/log.txt | grep -v "^A5 \|^U1\.\|^U2\.\|^C26\|^.sides" | cut -c1-260
/usr/bin/python3 scripts/_e472_show.py
