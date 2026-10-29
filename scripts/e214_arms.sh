#!/bin/sh
# E214 step 2: arms in parallel (B1 karabas already run). usage: e214_arms.sh
O=runs/builder/e214/p1b
sh scripts/e214_run.sh k kB2 --inner 1 --pass2 1 --far 1 > $O/kB2.txt 2>&1 &
sh scripts/e214_run.sh k kB3 --inner 1 --pass2 1 --far 1 --d1 1 > $O/kB3.txt 2>&1 &
sh scripts/e214_run.sh p pB1 --inner 1 --pass2 1 > $O/pB1.txt 2>&1 &
sh scripts/e214_run.sh p pB2 --inner 1 --pass2 1 --far 1 > $O/pB2.txt 2>&1 &
sh scripts/e214_run.sh p pB3 --inner 1 --pass2 1 --far 1 --d1 1 > $O/pB3.txt 2>&1 &
wait
