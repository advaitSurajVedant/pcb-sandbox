#!/bin/sh
# usage: e126_use.sh run|agg   (CPU, learned arm)
CUDA_VISIBLE_DEVICES= exec timeout 590 uv run python scripts/e125_use.py "$1" 24 240 --learned > runs/builder/e125/use_learned_$1.log 2>&1
