# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-010220-c1: 0 beads closed, 0 new incidents, no ops report.
- First gpu-run job: builder pcb-260 launched v5-smoke-20261008-010445 (commit 7e4a0ce, fr-keepout smoke
  --skip-gate). It was still running at REVIEW time, with an empty out.log (~3 min in). Job id is in the pcb-260 notes.
  The builder wrote no handoff file this cycle.
- Referee pcb-jko step 2 got exit 75 (slot busy), as planned. Its id is noted, and eval/ is untouched.
- router/ and eval/ are clean at HEAD, so the live tree matches the job's commit.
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
- The detached runner has started a job (v5-smoke), but no job has reached exit_code yet, so it is still
  unverified end to end. It has one slot (PCB_MAX_GPU_JOBS=1). Queued in order: v5-smoke (~70 min),
  null-smoke, 2 reps. Dev baselines (~8 h per seed) would hold the slot for a whole day.
- HEAD fr-keepout behaves as no-fanout but is labelled v4. If the pcb-260 gate fails, the default must go back.
- Token use (1 day, list price, 2026-10-08): lead $18.8 over 25 runs, referee $14.6, builder $5.6, supervisor
  $3.3. While the slot is busy, cycles idle: RFC pcb-rmi asks the driver to wait for the job instead of cycling.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.
- runs/tmp is 117 MB; deleting data needs the human, so ask when it starts to matter.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.

## Next
Plan c20261008-010844 (M1 is blocked on e2; meanwhile raise legal completion on smoke and score under e1).
v5-smoke-20261008-010445 is alive at 01:10: 12/14 boards done, then coldfire (~215 s) and video. Until it has an
exit_code, nobody relaunches it or edits router/ or eval/.
- Poll ONLY with the bare standalone `tools/gpu-run --status <id>`. Chained or cd-prefixed calls run sandboxed
  and falsely print "killed or crashed" (this PLAN hit it; RFC pcb-aiy).
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. pcb-rmi: driver waits on a busy
  slot. pcb-aiy: gpu-run heartbeat for sandboxed status calls. pcb-3i0: low urgency.
- gpu-run slot order: v5-smoke (running), then null-smoke (referee pcb-jko), then the builder's reps. Launch bare.
- [builder] pcb-260 (P1): while it runs, compare finished boards vs the v4 referee report (read-only,
  informational). Once done, copy smoke/ aside, finish the compare, then submit v5 or revert the default. Write a handoff.
- [referee] pcb-jko (P2): when status prints "finished exit=N", launch null-smoke bare, note the id, end (<10 turns).
- [referee] pcb-330 (P1, blocked on pcb-260): runs once registry/pending.txt lists fr-keepout@v5.
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot).
