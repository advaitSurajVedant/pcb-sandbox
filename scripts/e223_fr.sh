#!/bin/sh
cd /home/advait/pcb-sandbox
B=runs/builder/e223/smoke/b0
E201_NETS_FILE=$PWD/$B/fr.nets PCB_WITH_RULES=1 timeout 300 uv run python -m router.fr_keepout $B/fr_in.kicad_pcb $B/fr_dbg.kicad_pcb 120 0 --grid-net-width --reroute-net-width --mask-clearance --grid-rules --grid-legal --dangling-clean > $B/fr.out 2> $B/fr.err
echo rc=$?
tail -c 500 $B/fr.out
grep -v Debug $B/fr.err | tail -8 | cut -c1-300
