#!/bin/sh
# builds router/core/libguided_astar.so (E213: guided.py loads it with ctypes; falls back to Python if absent)
cd "$(dirname "$0")/.." && g++ -O2 -shared -fPIC -o router/core/libguided_astar.so router/core/guided_astar.cpp && echo built
