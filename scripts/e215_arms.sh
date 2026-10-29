#!/bin/sh
# usage: e215_arms.sh k|p <suffix> <tl list...>   suffix "" = trunk only; "c" = with --c1 1 --sv 1
W=$1; S=$2; shift; shift
X=""
if [ "$S" = "c" ]; then X="--c1 1 --sv 1"; fi
for t in "$@"; do
  echo "== $W tl$t $S"
  sh scripts/e215_run.sh $W ${W}T$t$S $t $X
done
