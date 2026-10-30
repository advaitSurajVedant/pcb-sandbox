#!/bin/sh
# usage: e223_run.sh <karabas|p8000> <outdir> [bundle_pass_through_args]
cd /home/advait/pcb-sandbox
B=$1; O=$2; shift; shift
if [ "$B" = karabas ]; then
 N=pcbench__karabas-nano_karabas-nano-revB; I=runs/builder/e209/rib/input.kicad_pcb; P=runs/builder/e209/$N/plan.json
 D=runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/$N/s0
else
 N=$(ls runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2 | grep P8000); D=runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/$N/s0
 I=$D/input.kicad_pcb; P=runs/builder/e209/$N/plan.json
fi
mkdir -p $O
/usr/bin/python3 router/bundle_after.py $D/routed.kicad_pcb $I $P $O "$@" > $O/run.log 2>&1
grep '^{' $O/run.log | cut -c1-900
