#!/bin/sh
# E360 step A: RES-fix arm on 2 boards, inline, lay cap 420 s. Out runs/builder/e360/fix2
cd /home/advait/pcb-sandbox
rm -rf runs/builder/e360/fix2
export E360_OUT=runs/builder/e360/fix2
export E360_LAYCAP=420
exec timeout 580 uv run python router/e360_lay.py --arms RESF --boards poncho_fpga_fpga-dongle,decelerator4030_decelerator4030 --procs 2
