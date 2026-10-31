#!/bin/sh
# usage: e267_run.sh <board> <cap> <tmax> <margin_mm> k1 k2 ...   (foreground, one line per open)
b=$1; cap=$2; tm=$3; mg=$4; shift 4
for k in "$@"; do
  timeout 400 uv run python scripts/e267_negotiate.py "$b" --only "$k" --cap "$cap" --tmax "$tm" --margin "$mg" 2>&1 | grep '^{' | cut -c1-330
done
