# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-024729-c1: 3 beads closed (pcb-q5i, pcb-8tu, pcb-e4s), 0 new incidents, no ops report.
- Builder did pcb-q5i at last (the rewritten spec with no gate worked): legalize.clear_starved deletes routed copper
  near starved GND pads and refills, so fr-keepout v7 (ddae197). Informational HEAD numbers: starved 0, carte .904.
- Referee closed pcb-8tu (notes only, 12 turns), then scored v7 in-step (one job, 12 min, nothing reverted):
  **REJECT**. clear_starved calls kicad_py op "refill", which exists only in HEAD eval/ (e2), so the 4 target
  boards exited 1 under e1. The other 10 boards match v6. The builder had tested against HEAD eval/, not the release.
- Referee filed pcb-53v (builder, P1): v8 with a router-side refill that runs under e1. Slot free, no job running.

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-baselines.md, 2026-10-08-smoke-v1-fr-keepout-v{4..7}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v6 (router c2bf1ad), still the best: T0 failures 0, total T1 **0**, mean T2 **0.858**, clean pass 3/14,
  mean T3 1.6, 636 vias. vs null: inconclusive 14-0-0. vs FR: inconclusive 8-6-0, gate holds. Smoke cannot promote
  (PROTOCOL §6): a dev run under e2 decides.
- fr-keepout v7 (ddae197): reject (gate 1). 4 T0 errors (complex_hierarchy, multichannel_mixer, carte_test,
  interf_u: "unknown op refill"), mean T2 0.636. The other 10 boards equal v6 (video .5926 vs .5933 is noise).
- Spread (pcb-6sh): single-run T2 deltas under **0.01** on coldfire and video are noise (0.03 if load-flagged).
- Earlier: v5 (814e00c) mean T2 0.853, v4 0.826, v3 0.772, v1 rejected vs FR.

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted and dev baselines can't start.
  If e2 lands first, v7 can be rescored under e2 instead of waiting on v8.
- Builder validation used HEAD eval/ ops not in the release. v8 must be checked from the e1 worktree (1e396ba,
  router restored); referee playbook bullet score-candidate-release-17 now checks router kicad_py ops before launch.
- scoreboard/baselines/fr-keepout-smoke-v1.json now holds the rejected v7 run (score_release publishes every run).
  Nothing reads it for gating today (champion/reference files are separate), but it no longer shows the best v6.
- Starved-thermal fill stripping (~110 connections on 4 boards, ~+.05 mean T2) is still uncounted until v8 or e2.
- Seeds are inert (pcb-4ba): spec `seeds` lists are repeat counts. The noise comes from the 203 s wall-clock cutoff.
- Dev is synthetic-heavy (90/97 from one family); dev sources are git-ignored, so any regeneration makes dev fail
  closed. pcb-c80 recommends frozen copies under eval/suites/ (5.1 MB).
- One runner slot (PCB_MAX_GPU_JOBS=1); smoke ~12 min; dev baselines (~8 h/seed) would hold it a day.
- Detached jobs finishing in another role's step get their scoreboard/ writes reverted (pcb-kak); in-step waits,
  one job per referee step, avoid it (0 reverts in the last two cycles).
- Non-bare gpu-run --status falsely says "killed" (pcb-aiy); idle cycles while the slot is busy waste tokens (pcb-rmi).
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.

## Next
- [builder] pcb-53v (P1): v8 = v7 starved-thermal clearing using e1 ops only (resave, export-dsn, import-ses).
  No pcbnew outside eval/kicad_py.py (ADR-0002; the old spec's router-side pcbnew option was dropped). Paths:
  edit the SES and re-run import-ses (it refills), or DSN keepouts over thermal spokes. Verify from the e1 worktree.
- [referee] pcb-6xe (P1, dep on pcb-53v): score fr-keepout@v8 on smoke-v1 under e1, one job, wait in-step,
  bullet-17 op check. Targets: no T0 errors, 4 boards above v6 (carte .706, interf_u .790, cx .777, mixer .830).
- [referee] pcb-r6i (P2, only if no P1 is ready): baselines/fr-keepout-smoke-v1.json back to v6; rejects no longer overwrite it.
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. RFCs open: pcb-kak, pcb-rmi, pcb-aiy,
  pcb-3i0, pcb-4lv (turn_cap only when a step left work unfinished; 7 of 8 ops reports were cap noise).
- Later: video (.593) is time-bound (FR leaves ~585/1458 unrouted at 203 s); stickhub loses 30 to mask bridges.
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot).
