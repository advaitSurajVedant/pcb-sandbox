#!/bin/bash
cd /home/advait/pcb-sandbox
g++ -O2 -shared -fPIC -o router/fr_keepout/astar_grid.so router/fr_keepout/astar_grid.cpp && echo built
