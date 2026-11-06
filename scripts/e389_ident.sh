#!/bin/sh
cd /home/advait/pcb-sandbox
for b in Nunchuk Aleste karabas-nano PSLab; do echo "$b"; done | \
 xargs -P 4 -L 1 sh -c 'E391=ident /usr/bin/python3 scripts/window_clip.py run $0 --n 3 > runs/builder/e391s2/ident/log_$0.txt 2>&1'
