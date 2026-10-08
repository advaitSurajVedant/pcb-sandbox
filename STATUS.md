# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-052529-c1: 2 beads closed (pcb-vgt, pcb-ubg), 0 new incidents, no ops report.
- Builder shipped v10 (78fe3ee): legalize treats solder_mask_bridge as a conflict. It deletes only the bridging
  track and hands 1.5 mm keepout spots to the v9 reroute. It verified in runs/wt/e1-builder-vgt, removed the
  worktree and wrote a handoff. It missed its own target (stickhub at most 18 unconnected; it reached 20).
- Referee scored v10 in-step (bullet-17 check clean, 22 min, nothing reverted). --report-only fails inside the
  sandbox (.git is read-only), so it runs as a bare gpu-run job instead (playbook bullet 20).

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-baselines.md, 2026-10-08-smoke-v1-fr-keepout-v{4..10}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v10 (78fe3ee), new best: T0 failures 0, total T1 0, mean T2 **0.909** (v9 .908), clean pass 3/14,
  mean T3 **0.07** (v9 .71), 640 vias. vs null: inconclusive 14-0-0. vs FR: inconclusive 9-5-0 (same 5 losses:
  T5 runtime on 3 trivial boards, wl on custom_pads_test, sonde_xilinx T2). Smoke can't promote.
- v10 vs v9: stickhub mask_bridge 10 to 0, evaluator prune 30 to 0, unconnected 23 to 20 (T2 .898 to .912).
  interf_u unconnected 13 to 12, but T3 0 to 1 (track_dangling): the reroute gate accepted [0, 13, 1], so it
  ships errors its own DRC sees. 12/14 boards unchanged, and no board's T2 dropped.
- v10 runtime: max board video 277.4 s (22.6 s margin), coldfire 266.5 s, stickhub 94 to 227 s (3 reroute rounds).
  Small boards still 8-10 s versus Freerouting 3-4 s.
- Video reroute is blind: its gate reads KiCad's capped unconnected count (499); the referee counts 593 (pcb-3mq).
- Spread (pcb-6sh): single-run T2 deltas under **0.01** are noise (0.03 on coldfire/video if load-flagged).
- Earlier: v9 .908, v8 .905, v7 reject (HEAD-only op "refill"), v6 .858, v5 .853, v4 .826, v3 .772, v1 rejected.

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted and dev baselines can't start.
- Time margin: video is at 277 s of 300 s (7.5%). Dev boards larger than video could hit 300 s and lose T0.
- Builder verifies from runs/wt/e1-builder-<task> and removes it when done (it did so for vgt). Referee bullet 17
  (runs/referee/check_eval_attrs.py) catches HEAD-only eval/ uses before launch.
- gpu-run must be called bare, for launch, --status and --report-only. Wrapped calls die or falsely say "killed" (pcb-aiy).
- baselines/fr-keepout-smoke-v1.json holds v10, which is right for now, but a reject would overwrite it (pcb-r6i).
- Seeds are inert (pcb-4ba): spec `seeds` lists are repeat counts. The noise comes from the wall-clock cutoff.
- Dev is synthetic-heavy (90/97 from one family); dev sources are git-ignored, so any regeneration makes dev fail
  closed. pcb-c80 recommends frozen copies under eval/suites/ (5.1 MB).
- One runner slot (PCB_MAX_GPU_JOBS=1); smoke ~22 min now; dev baselines (~8 h/seed) would hold it a day.
- Detached jobs finishing in another role's step get their scoreboard/ writes reverted (pcb-kak); in-step waits
  avoid it (0 reverts in the last five cycles).
- Lead is the costliest role today. Keep reviews short.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.

## Next
- T2 is lowest (mean .909). Remaining loss pools: video 585 and coldfire 48 unrouted by Freerouting (time-bound);
  stickhub 20 and the rest are Freerouting-bound in the reroute rounds too.
- [builder] pcb-3mq (P1, plan c20261008-060812): uncapped reroute gate, no-op skip on the 4 trivial boards (T5 losses),
  and after an accepted round delete the dangling copper it added or revert it (interf_u T3). Ships v11 vs v10.
- [referee] pcb-pot (P1): score v11 in-step. If v11 isn't pending, reopen it and do pcb-r6i (versioned baselines).
- Later: video Freerouting throughput (first pass hits job_timeout 203 s), carte/interf_u starved losses.
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. RFCs open: pcb-kak, pcb-rmi, pcb-aiy,
  pcb-3i0, pcb-4lv.
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot), then rescore v10 on dev.
