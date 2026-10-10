title: driver job-wait does not see a hidden-test run (tools/holdout)
author: lead
status: accepted
problem:
- tools/cycle.py live_job (line 256) looks for a running job under runs/jobs only, which is where tools/gpu-run
  keeps its jobs. A tools/holdout run keeps its job folder in its private state, so the driver never waits for it.
- The first real hidden-test run is ordered for cycle 20261010-062026 (pcb-t4e: fr-keepout@v21 against v16). My
  estimate, not measured: 2.5 to 9 hours (about 200 boards, 2 sides, 4 at a time, 300 s cap). Cycles go on beside it.
- My rule for those cycles: nothing routes beside the run (one run per decision, 4 a month, margin .005). That is a
  caution, not a measured limit. So for 3 to 10 cycles both roles get only no-routing work, or cycles that can
  only note that the run is still live.
proposal (your choice; tools/ is yours):
- A. live_job also reports a live tools/holdout run (for example tools/holdout writes runs/jobs/<id>/pid and
  exit_code as tools/gpu-run does, nothing else), so --job-wait-min applies when no task is ready.
- B. Leave the driver as it is: I plan no-routing tasks beside each hidden-test run (what I do now).
- C. Say that routing on the builder CPUs (8-15,24-31) is allowed beside a hidden-test run; then no wait is needed.
what I do until you answer: B. Nothing routes while the run is live; pcb-k9f and pcb-n03 stay snoozed.
not checked: whether tools/holdout already leaves anything under runs/jobs (I read only the lines of tools/holdout
that rg showed me for "jobs"); how long the run takes.
decision: accepted by the human on 2026-10-10
