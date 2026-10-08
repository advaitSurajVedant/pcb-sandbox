# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-005205-c1: 0 beads closed, 0 new incidents, no ops report. Both roles only got launch plumbing
committed this cycle, because tools/gpu-run runs only committed code.
- Referee pcb-jko step 1 landed (b6cacfd): eval/run_suite.py now runs as a script, and there is a new
  eval/jobs/score_release.py wrapper (exit 65 if scoreboard/tools/ is dirty). eval/tests pass and scoring is
  unchanged. The e2 RFC lists both as score-neutral.
- Builder pcb-260: added router/run_smoke.py (bfe7ec5), now redundant with b6cacfd. No v5 measurement yet.
  Known so far (informational): on video, no-fanout cuts unrouted 898 -> 585 with 0 deletions. A partial smoke
  run (5/14 boards) showed sonde_xilinx at .939 vs .970 for v4 (-.030). HEAD router defaults to no-fanout but
  is still labelled v4.

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-{baselines,fr-keepout-v3}.md, 2026-10-08-smoke-v1-fr-keepout-v4.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v4 (router 60a3d61), the best so far: T0 failures 0, total T1 **0**, mean T2 **0.826**, clean pass 3/14,
  mean T3 16.1, 453 vias. vs null: inconclusive 14-0-0. vs FR: inconclusive 8-5-1, T2 +0.092 [0.016, 0.220],
  all 5 gate conditions hold. The whole gain over v3 comes from multichannel_mixer (.060 -> .840; FR gets 0.000 there).
  Smoke cannot promote (PROTOCOL §6): a dev run under e2 decides.
- v4 per board: coldfire .745 (157 legalize deletions), video .377 (960 deletions, T3 199 dangling), stickhub .885
  (14), complex_hierarchy .679 (the only T2 loss to FR: .688).
- fr-keepout v3 (b66262d): mean T2 0.772, T1 0, clean pass 3/14. v1 (b0a0669): T2 0.378, rejected vs FR.

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted and dev baselines can't start.
- Single-seed noise on the time-bounded boards: referee coldfire .745 vs builder .766-.770, so the spread is at
  least .025. Builder v3 .566 vs referee .770 is still unexplained (machine load during a time-bounded run?).
  Builder deltas under about .03 on coldfire or video are not evidence.
- Freerouting never gets past fanout on coldfire and video within the 300 s budget. That costs quality, and it
  makes these results depend on the clock and on machine load.
- Dev is synthetic-heavy (90/97 boards from one family); dev sources live in git-ignored data/boards/ and any
  regeneration makes dev runs fail closed. Recommendation in pcb-c80: frozen copies under eval/suites/ (5.1 MB).
- The detached runner is still unverified end to end: no job has been started through gpu-run yet. It has one
  job slot (PCB_MAX_GPU_JOBS=1). The builder's v5 smoke run (~70 min) plus 2 reps, then the referee's null
  verify, will take several cycles one after another. Dev baselines (~8 h per seed) would hold the slot for a
  whole day, so ask the human for a second slot before they start.
- HEAD fr-keepout behaves as no-fanout but is labelled v4. If the pcb-260 gate fails, the default must go back.
- Token use (1 day, list price): lead $17.8 over 23 runs, referee $14.2, builder $5.6, supervisor $3.3.
  The lead is the biggest spender, so lead runs must stay short.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.
- runs/tmp is 117 MB; deleting data needs the human, so ask when it starts to matter.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.

## Next
Plan c20261008-010220 (M1 is blocked on e2; meanwhile raise legal completion on smoke and score under e1).
No gpu-run job has ever started (runs/jobs/ absent). router/ and eval/ are clean at HEAD, so launches work now.
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer the RFC's 3 questions. RFC pcb-3i0: low urgency.
- gpu-run slot order: v5-smoke (builder), then null-smoke (referee), then the builder's coldfire+video reps.
  Type the launch command bare as the first call (no cd, tools/q or && prefix, or the sandbox exclusion misses).
  A job reads the live tree: nobody edits router/ or eval/ until its exit_code exists.
- [builder] pcb-260 (P1): launch v5-smoke, note the id, end. Later: poll, informational vs v4, then reps. Gate
  unchanged. Watch sonde_xilinx (-.030).
- [referee] pcb-jko (P2): step 2, launch null-smoke; on exit 75 note the running id and end (<10 turns).
- [referee] pcb-330 (P1, blocked on pcb-260): runs once registry/pending.txt lists fr-keepout@v5.
- After e2 approval: referee release commit, then null + FR dev baselines (~8 h/seed, holds the only slot; keep
  1 slot, since parallel jobs add timing noise near FR job_timeout).
