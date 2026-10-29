#!/bin/sh
# E215: usage e215_run.sh k|p <tag> <tl 0|1|2> [more trunk flags]
W=$1; T=$2; TL=$3; shift; shift; shift
export E215_ORACLE=runs/builder/e215/${W}_or.json
sh scripts/e214_run.sh $W $T --inner 1 --tl $TL "$@"
