---
name: plan-combined-job-worker-cap-check-load
description: Combined gpu-run job with nproc-2 layout workers beside 2 arms overloaded the box (E313+E311, 11-01) and killed both arms; cap total Freerouting workers ~12 and check uptime/free at PLAN
metadata:
  type: feedback
---
A combined job (router/e313_e311_job.py) ran E311 at --jobs nproc-2 = 30 beside E313's 2 arms: load 46 on 32 cores, 57 of 61 GB used. Within 5 min the control arm's Freerouting died ("no session" at 160 s, log stopped after 3 s) and the lane arm's lane_ribbon_lay hit its 300 s subprocess timeout; E311 had 0 rows after 8 min.

**Why:** each Freerouting JVM takes ~2 GB, and wall-clock budgets/timeouts lose work under CPU contention, so results from an overloaded job are lost or biased, not just slow.

**How to apply:** when a spec launches several routing runs, cap the total at ~12 Freerouting processes (E311 --jobs 10 + 2 arms). At PLAN after any launch, run `uptime; free -g` and jq the first run.json exits before trusting the ETA. A lost pair from overload is plumbing: extend the budget once (+1) and rerun alone with committed code (no edit, so it can launch the same step). See [[plan-slot-held-chain-two-jobs]], [[plan-launcher-in-scripts-refused-one-job-per-role]].
