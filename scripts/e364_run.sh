#!/bin/sh
# E364 step 1: RESF + E364_POPSCALE=$1 on 2 boards inline, lay cap 420 s. Out runs/builder/e364/k$1
cd /home/advait/pcb-sandbox
rm -rf runs/builder/e364/k$1
export E360_OUT=runs/builder/e364/k$1
export E360_LAYCAP=420
export E364_POPSCALE=$1
exec timeout 580 uv run python router/e360_lay.py --arms RESF --boards poncho_fpga_fpga-dongle,decelerator4030_decelerator4030 --procs 2
