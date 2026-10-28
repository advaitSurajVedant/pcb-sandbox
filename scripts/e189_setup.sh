#!/bin/bash
# usage: e189_setup.sh <board-substring> -> runs/builder/e189/<tag>/ laid out like the Referee's s0 folder (input files only)
S=$(ls -d runs/eval/fr-keepout@v54-e14-c1/dev-v2-rs2/*$1*/s0 | head -1)
D=runs/builder/e189/$1/runs/eval/e189/dev-v2-rs2/$(basename $(dirname $S))/s0
rm -rf runs/builder/e189/$1
mkdir -p $D
for f in $S/input.*; do cp $f $D/; done
echo $D
