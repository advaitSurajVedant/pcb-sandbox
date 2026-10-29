#!/bin/sh
# E214 step 3: arms C1, C2 (A = step-1 settings). usage: e214_c.sh <board k|p> <arm A|C1|C2>
O=runs/builder/e214/p1c
mkdir -p $O
W=$1; A=$2
case $A in
 C1) F="--inner 1 --c1 1";;
 C2) F="--inner 1 --c1 1 --c2 1";;
 A) F="--inner 1";;
esac
sh scripts/e214_run.sh $W $W$A $F > $O/$W$A.txt 2>&1
