#!/usr/bin/env bash
# E578: Freerouting by hand on runs/e578/{a,b}/board.dsn; a = plain, b = v74 switches. One core each.
R=/home/advait/pcb-sandbox
cd "$R/runs/e578/a" && taskset -c 30 "$R/tools/freerouting" -de board.dsn -do board.ses -mt 1 --router.job_timeout=00:08:00 > freerouting.log 2>&1 &
cd "$R/runs/e578/b" && taskset -c 31 "$R/tools/freerouting" -de board.dsn -do board.ses -mt 1 --router.job_timeout=00:08:00 --router.fanout.enabled=false --router.scoring.via_costs=50 > freerouting.log 2>&1 &
wait
ls -la "$R/runs/e578/a" "$R/runs/e578/b" | head -12
