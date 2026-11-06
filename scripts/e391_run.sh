#!/bin/sh
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e391s2/keep runs/builder/e391s2/ident
for a in keep ident; do for b in Nunchuk Aleste karabas-nano PSLab; do echo "$a $b"; done; done | \
 xargs -P 8 -L 1 sh -c 'E391=$0 /usr/bin/python3 scripts/window_clip.py run $1 --n 3 > runs/builder/e391s2/$0/log_$1.txt 2>&1'
