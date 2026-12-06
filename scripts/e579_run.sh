#!/usr/bin/env bash
# E579: Freerouting by hand, fanout on (arm on) vs off (arm off), 8 runs in parallel, 1 thread each, cores 12-15,28-31.
# job_timeout = v74's share per board (from earlier v74-plan logs). via_costs=50 as v74 passes it.
R=/home/advait/pcb-sandbox
declare -A JT=( [epaper]=00:05:04 [120ch]=00:16:28 [pslab]=00:22:35 [p8000]=00:20:24 )
declare -A SRC=( [epaper]=$R/runs/e577/w/wrapper.dsn
  [120ch]=$R/runs/e579/kitspace_120-channel-test-board/wrapper.dsn
  [pslab]=$R/runs/e579/kitspace_PSLab/wrapper.dsn
  [p8000]=$R/runs/e579/P8000_WDC_Emulator_P8000_WDC_Emulator/wrapper.dsn )
cores=(12 13 14 15 28 29 30 31); i=0
for b in epaper 120ch pslab p8000; do
  for arm in on off; do
    d=$R/runs/e579/$b-$arm; mkdir -p $d; cp ${SRC[$b]} $d/board.dsn
    extra=""; [ $arm = off ] && extra="--router.fanout.enabled=false"
    ( cd $d; s=$(date +%s); taskset -c ${cores[$i]} $R/tools/freerouting -de board.dsn -do board.ses -mt 1 \
        --router.job_timeout=${JT[$b]} --router.scoring.via_costs=50 $extra > freerouting.log 2>&1; echo $(( $(date +%s) - s )) > secs.txt ) &
    i=$((i+1))
  done
done
wait
