---
name: plan-relaunch-died-stale-worktree-load-split
description: Referee two_runs relaunch died in 1 s on "missing but already registered worktree" after quarantine without prune (3rd time v40 r2 never ran); load 17-19 from an unpinned data job → launch the decisive pair now, the 3rd plan after the data job
metadata:
  type: feedback
---
Moving runs/wt/<run> to quarantine leaves git's worktree registration; aa_runs' `git worktree add` then fails ("missing but already registered"), rc [1,1], and the job dies at once (E196/E190 job 10-28 12:26 local; the 3rd launch where v40 r2 never ran). Also the Referee launched without the third plan (v55) the lead asked for.

**Why:** quarantine is not prune; and a 60 s check that only reads "running" misses a job whose arms all died.
**How to apply:** launch specs say "if 'already registered', git worktree prune and relaunch" and the 60 s check names each arm's runs/wt folder filling. Before a multi-plan job, read `uptime`: an unpinned builder data job (E194, load ~17 on 32 logical) + 3 plans × 8 cpus overloads → launch the main bet's pair (candidate + same-job control) now, the other plan as its own job when the data job ends. Related: [[plan-two-runs-arm-refused-stale-worktree]].
