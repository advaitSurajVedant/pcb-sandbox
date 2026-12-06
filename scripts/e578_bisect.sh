#!/usr/bin/env bash
# E578 bisect: c = fanout off only, d = via cost 50 only. Same DSN, one core each.
R=/home/advait/pcb-sandbox
for k in c d; do mkdir -p $R/runs/e578/$k; cp $R/runs/e577/w/wrapper.dsn $R/runs/e578/$k/board.dsn; done
cd $R/runs/e578/c && taskset -c 30 $R/tools/freerouting -de board.dsn -do board.ses -mt 1 --router.job_timeout=00:08:00 --router.fanout.enabled=false > freerouting.log 2>&1 &
cd $R/runs/e578/d && taskset -c 31 $R/tools/freerouting -de board.dsn -do board.ses -mt 1 --router.job_timeout=00:08:00 --router.scoring.via_costs=50 > freerouting.log 2>&1 &
wait
