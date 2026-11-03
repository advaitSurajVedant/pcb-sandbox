---
name: plan-combined-job-worker-cap-check-load
description: Combined job 30 workers + 2 arms overloaded the box (E313+E311, 11-01) and killed the control arm; but the lane arm's death was a FIXED 300 s lay timeout, which recurred alone at load ~3-10 → read err.log before blaming load; cap ~12 FR workers
metadata:
  type: feedback
---
A combined job (router/e313_e311_job.py) ran E311 at --jobs nproc-2 = 30 beside E313's 2 arms: load 46 on 32 cores, 57 of 61 GB used. The control arm's Freerouting died ("no session" at 160 s). The lane arm died at lane_ribbon.py prepare()'s fixed `timeout=300` on lane_ribbon_lay. I blamed both on overload and extended E313 +1 for a rerun "alone"; the rerun (e313-20261101-010240, load ~3-10) lost the lane arm at 300.5 s again: the lay with `--lane-ribbon all` on P8000 just takes over 300 s.

**Why:** two failures at once looked like one cause; the err.log traceback named a hard clock cap (against the time plan 8.2), costing one more ~30 min run.

3rd death (11-03): I spec'd "cap grows with the budget"; the builder set 25% of 2178 s = 534.5 s and the lay still ran past it (dry2 11-01: ~290 s on the same input, load 12/32 now). Raising a clock cap without timing the lay alone first cost a 3rd run and left the main bet behind a 3 h learn job again.

**How to apply:** before a rerun of a stage that timed out, the spec times that stage ALONE (profile, per-item times) and fixes it or makes it stop on no progress; never only a bigger cap. Cap total Freerouting processes ~12. When an arm dies, read its err.log tail at PLAN before naming a cause; an exit at a round number of seconds (300.x) is a fixed timeout, not load. Spec the cap to grow with the board budget before rerunning. At PLAN after any launch, `uptime; free -g` and jq the first run.json exits. See [[plan-slot-held-chain-two-jobs]], [[plan-launcher-in-scripts-refused-one-job-per-role]].
