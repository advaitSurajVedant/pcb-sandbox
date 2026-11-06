#!/bin/sh
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e390/cur runs/builder/e390/obst
for a in cur obst; do for b in Nunchuk Aleste karabas-nano PSLab; do echo "$a $b"; done; done | \
 xargs -P 8 -L 1 sh -c 'E390=$0 /usr/bin/python3 scripts/window_clip.py run $1 --n 3 > runs/builder/e390/$0/log_$1.txt 2>&1'
