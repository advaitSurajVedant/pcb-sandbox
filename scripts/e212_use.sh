#!/bin/sh
# E212 step 3: one arm on one board. usage: e212_use.sh k|p <arm>
sh scripts/e214_run.sh $1 $1_arm$2 --inner 1 --arm $2
