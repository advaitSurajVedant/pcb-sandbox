#!/bin/sh
for x in "k 1" "k 2" "k 3" "p 0" "p 1" "p 2" "p 3"; do sh scripts/e212_arm.sh $x > /dev/null 2>&1; echo done $x >> runs/builder/e212/use/progress.txt; done
