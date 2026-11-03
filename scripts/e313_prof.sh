#!/bin/bash
cd /home/advait/pcb-sandbox
T=${TMPDIR:-/tmp/claude-1000}
S=$(date +%s)
timeout 590 /usr/bin/python3 -m cProfile -o $T/lay.prof -m router.fr_keepout.lane_ribbon_lay runs/builder/e313/dry2/fr-work/board.kicad_pcb $T/rb.kicad_pcb > $T/lay.out 2> $T/lay.err
echo "exit $? secs $(( $(date +%s) - S ))"
tail -12 $T/lay.err
