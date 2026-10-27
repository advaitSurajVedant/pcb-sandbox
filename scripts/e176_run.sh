#!/bin/bash
# usage: e176_run.sh <name> <input board dir>
set -e
cd /home/advait/pcb-sandbox
n=$1; src=$2
w=runs/builder/e176/$n; mkdir -p $w
cp $src/input.kicad_pcb $w/in.kicad_pcb
S=eval/suites/rs/dev-v2-rs/$(basename $src)
cp $S/input.kicad_pro $w/in.kicad_pro
cp $S/input.kicad_dru $w/in.kicad_dru
req=-
for suite in dev-v2-rs place-v2-rs; do q=eval/suites/rs/$suite/$(basename $src)/input.required.json; [ -f $q ] && req=$q && break; done
PCB_PLAN_MARGIN_MM=0 /usr/bin/python3 -m router.fr_keepout.e136 $w/in.kicad_pcb $w/board.kicad_pcb $req 900 | tail -1 > $w/plan.json
cp $w/in.kicad_pro $w/board.kicad_pro
tools/kicad-cli pcb drc --format json --output $w/drc.json $w/board.kicad_pcb >/dev/null 2>&1 || true
cat $w/plan.json | head -c 600
