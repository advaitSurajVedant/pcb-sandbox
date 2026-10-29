#!/bin/sh
# E213 step 2: karabas with several lane weights k in one script (b0.6 v8), then DRC vs input, loss table, length.
# usage: e213_follow.sh <k> [<k> ...]   -> runs/builder/e213/f<k>.*  and f<k>.summary.txt
E=runs/builder/e209
O=runs/builder/e213
IN=$E/rib/input.kicad_pcb
PL=$E/pcbench__karabas-nano_karabas-nano-revB/plan.json
RAW=runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb
tools/kicad-cli pcb drc --severity-error --format json -o $O/kIn_drc.json $IN > /dev/null 2>&1
for K in "$@"; do
  T=f$K
  /usr/bin/python3 router/core/guided.py $IN $PL $O/$T.kicad_pcb $O/$T.json --b 0.6 --v 8 --k $K | cut -c1-300 > $O/$T.summary.txt
  tools/kicad-cli pcb drc --severity-error --format json -o $O/${T}_drc.json $O/$T.kicad_pcb > /dev/null 2>&1
  python3 scripts/e209_drccmp.py $O/${T}_drc.json $O/kIn_drc.json >> $O/$T.summary.txt 2>&1
  uv run python scripts/e213_loss.py $T $IN $O/$T.kicad_pcb $RAW $PL $O/loss_$T.json | cut -c1-900 >> $O/$T.summary.txt 2>&1
  /usr/bin/python3 scripts/e213_len.py $PL $O/$T.kicad_pcb $RAW >> $O/$T.summary.txt 2>&1
done
echo done > $O/follow.done
