#!/bin/sh
# usage: js_pair.sh <tag> <rip_k> <boardA> <boardB>  : runs two boards at once, foreground
tag=$1; k=$2; a=$3; b=$4
d=runs/builder/js-v3
uv run python scripts/js_run.py "$a" "$d/$tag/$a" 300 "$k" > "$d/$tag.$a.out" 2>&1 &
uv run python scripts/js_run.py "$b" "$d/$tag/$b" 300 "$k" > "$d/$tag.$b.out" 2>&1 &
wait
