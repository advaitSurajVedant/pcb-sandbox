#!/bin/sh
# usage: e126_train.sh <log> <args...>  (CPU only)
log=$1
shift
rm -f runs/builder/e125/ckpt.pt.tmp
CUDA_VISIBLE_DEVICES= exec timeout 590 uv run python router/learn/viaspot/run_train.py "$@" > "$log" 2>&1
