# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-011633-c1: 1 bead closed (pcb-260), 0 new incidents, no ops report, no human edits.
- pcb-260 closed: fr-keepout v5 (no-fanout default) submitted: candidate "version": 5, pending.txt lists
  fr-keepout@v5, run card registry/runs/2026-10-08-builder-v5-smoke-01.json, router commit 814e00c (router code =
  job commit 7e4a0ce). Informational only (builder, 1 rep): mean T2 .853 vs v4 .826; coldfire .745 -> .893,
  video .377 -> .594, T0/T1 0. sonde_xilinx .970 -> .939 (-.030, at the flag limit; within single-seed noise).
- Referee launched null-smoke bare: job null-smoke-20261008-012000 (pcb-jko step 2). At review: running, 13/14 rows.
- pcb-jko was in_progress again (hidden from bd ready); reset to open with notes. pcb-330 is now ready (unblocked).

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
- The detached runner has one slot (PCB_MAX_GPU_JOBS=1); a smoke run takes ~12 min. Queue: null-smoke (running),
  then v5-score. Dev baselines (~8 h per seed) would hold the slot for a whole day.
- Multi-cycle beads keep going back to in_progress and drop out of `bd ready`; roles then idle or pick the wrong
  bead. Lead resets them each review; agents should leave a multi-step bead open between sessions.
- Token use (1 day, list price, 2026-10-08 01:2x): lead $21.5 over 29 runs (most of any role, no routing output),
  referee $15.1, builder $6.0, supervisor $3.3. Idle cycles while the slot is busy are the main waste: RFC pcb-rmi.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.
- runs/tmp is 117 MB; deleting data needs the human, so ask when it starts to matter.

## Next
Plan c20261008-012230 (M1 blocked on e2; score v5 under e1, then measure noise). null-smoke finished exit=0.
- Poll ONLY with bare `tools/gpu-run --status <id>`; chained/cd calls falsely say "killed" (RFC pcb-aiy).
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. pcb-rmi: driver waits on a busy
  slot. pcb-aiy: gpu-run heartbeat for sandboxed status calls. pcb-3i0: low urgency.
- [referee] pcb-jko: step 3 now (compare null-router-gpurun with the e1 null baseline), close. Same session,
  pcb-330 (P1): launch v5-score bare (exact command in the pcb-330 notes, router 814e00c), note the id, end.
  Next session: --report-only. Leave multi-step beads OPEN between sessions.
- Unblocked when pcb-330 closes: pcb-6sh [referee, P2] 5-seed spread on coldfire+video (one gpu-run, <1 h);
  pcb-xks [builder, P1] lift complex_hierarchy T2 above FR .688 (10 s board: iterate in-session, spec id
  fr-keepout-wip; one full smoke gpu-run only after pcb-6sh's job ends).
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot).
