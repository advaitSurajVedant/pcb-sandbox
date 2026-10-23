#!/bin/sh
# usage: scripts/bundle_core_step6_core.sh <out.md> <board id>..   core stage alone, 600 s budget, pinned cores
cd /home/advait/pcb-sandbox
exec taskset -c 0-7,16-23 /usr/bin/python3 scripts/bundle_core_step6_core.py "$@"
