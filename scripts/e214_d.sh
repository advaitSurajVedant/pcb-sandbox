#!/bin/sh
# E214 step 4: arms D1 (c1+sv), D2 (c1+sv+fk 3). usage: e214_d.sh <k|p> <D1|D2>
O=runs/builder/e214/p1d
mkdir -p $O
W=$1; A=$2
case $A in
 D1) F="--inner 1 --c1 1 --sv 1";;
 D2) F="--inner 1 --c1 1 --sv 1 --fk 3";;
esac
sh scripts/e214_run.sh $W $W$A $F > $O/$W$A.txt 2>&1
