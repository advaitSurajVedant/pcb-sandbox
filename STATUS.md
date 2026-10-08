# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-010844-c1: 0 beads closed, 0 new incidents, no ops report, no human edits.
- gpu-run job v5-smoke-20261008-010445 (commit 7e4a0ce) finished exit=0 at about 01:16: the first detached job
  to complete end to end. out.log stays empty while a job runs, so read progress from results.jsonl.
  Informational only (builder, HEAD eval, --skip-gate): T0 fail 0, T1 0, mean T2 .853 (v4 referee .826), clean 3/14,
  mean T3 2.0 (v4 16.1). Unscored until pcb-330.
- router/ and eval/ have no diff vs 7e4a0ce, so the live tree still matches the job.
- Builder went idle: pcb-260 is in_progress, so `bd ready` hid it and the in-flight compare was skipped. It did
  write a handoff. Referee polled bare twice and correctly did not launch null-smoke.
- Informational only (builder): on video, no-fanout cuts unrouted 898 -> 585 with 0 deletions, and sonde_xilinx
  went .970 -> .939 in a partial run. HEAD router defaults to no-fanout but is still labelled v4.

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
- The detached runner has one slot (PCB_MAX_GPU_JOBS=1); v5-smoke took ~12 min. Queued in order: null-smoke
  (referee), then 2 builder reps. Dev baselines (~8 h per seed) would hold the slot for a whole day.
- HEAD fr-keepout behaves as no-fanout but is labelled v4. If the pcb-260 gate fails, the default must go back.
- Token use (1 day, list price, 2026-10-08): lead $18.8 over 25 runs, referee $14.6, builder $5.6, supervisor
  $3.3. While the slot is busy, cycles idle: RFC pcb-rmi asks the driver to wait for the job instead of cycling.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.
- runs/tmp is 117 MB; deleting data needs the human, so ask when it starts to matter.

## Next
Plan c20261008-011633 (M1 blocked on e2; meanwhile raise legal completion on smoke and score it under e1).
The slot is free (v5-smoke exit=0). pcb-jko was in_progress with an expired lease, so it is open again.
- Poll ONLY with bare `tools/gpu-run --status <id>`; chained/cd calls falsely say "killed" (RFC pcb-aiy).
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. pcb-rmi: driver waits on a busy
  slot. pcb-aiy: gpu-run heartbeat for sandboxed status calls. pcb-3i0: low urgency.
- Slot order: null-smoke (pcb-jko), then v5-score (pcb-330). Builder reps are dropped: the referee run decides.
- [builder] pcb-260 (P1): copy the v5 run aside, compare per board with the v4 referee json. If mean T2 > .826
  and T0/T1 = 0, submit v5 (version 5, pending.txt, run card); otherwise revert to v4. Close it, write a handoff.
- [referee] pcb-jko (P2): launch null-smoke bare as the first call, note the id, end (<10 turns). Step 3 next.
- [referee] pcb-330 (P1): once null-smoke has an exit_code and pending lists v5, launch
  eval/jobs/score_release.py under gpu-run (not run_in_background), note the id, report next session.
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot).
