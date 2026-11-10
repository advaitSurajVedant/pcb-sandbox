#!/bin/bash
# E501 s3 smoke: v63 command + finisher (after last pass) on Aleste and pwm-2420, budget 300 s
cd /home/advait/pcb-sandbox
C=runs/builder/e501/s3/cases
mkdir -p runs/builder/e501/s3/smoke
for b in "$@"; do
  d=runs/builder/e501/s3/smoke/$b
  mkdir -p $d
  if [ ! -d $C/$b ]; then
    echo "missing $b" >> runs/builder/e501/s3/smoke/done.txt
    continue
  fi
  cp $C/$b/input.* $d/
  PCB_E190=1 PCB_E329=1 E329_PLAN_DIR=$PWD/data/trunks PCB_OWN_FINISHER=1 PCB_FINISHER_R4=1 PCB_FINISHER_ORDER=after PCB_STAGES=1 \
   uv run python -m router.fr_keepout $d/input.kicad_pcb $d/routed.kicad_pcb 300 0 --grid-net-width --reroute-net-width --mask-clearance --grid-rules --fr-ripup --grid-legal --dangling-clean --power-pour-after --retry-left > $d/log.txt 2>&1
  echo "$b exit $?" >> runs/builder/e501/s3/smoke/done.txt
done
