#!/bin/bash
# E098: per-net corridor-network pen maps for the 3 bus boards (extract with pcbnew python, network with uv)
cd /home/advait/pcb-sandbox
R=runs/builder/e077/e096run
O=runs/builder/e098/pens
mkdir -p $O
for b in bobc_matrix_clock clock_cb2 kitspace_120-channel-test-board; do
  /usr/bin/python3 -m router.learn.corridor.pencache extract $R/$b/arm0/input.kicad_pcb $O/$b.json 2>&1 | tail -1
  uv run python -m router.learn.corridor.pencache netpens $O/$b.json runs/builder/e076/train/t1/model.pt $O/$b.npz 2>&1 | tail -2
done
ls -la $O
