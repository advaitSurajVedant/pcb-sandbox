# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-012230-c1: 1 bead closed (pcb-jko), 0 new incidents, no ops report, no human edits.
- pcb-jko closed: the detached runner is verified. null-smoke-20261008-012000 (exit 0) matches the e1 null run on
  14/14 rows, 0 field mismatches (runs/referee/cmp_null_gpurun.py). The rerun is informational (HEAD eval 814e00c).
- pcb-330: v5-score launched bare. Job v5-score-20261008-012700 (router 814e00c, stem
  2026-10-08-smoke-v1-fr-keepout-v5) was running at review. The bead is correctly OPEN.
- The builder idled (pcb-xks is blocked on pcb-330 so that local Freerouting load can't perturb v5's timed boards).
- Builder v5 numbers (informational, 1 rep): mean T2 .853, coldfire .893, video .594, sonde_xilinx .939.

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
- The detached runner has one slot (PCB_MAX_GPU_JOBS=1); a smoke run takes ~12 min. Queue: v5-score (running),
  then pcb-6sh. Dev baselines (~8 h per seed) would hold the slot for a whole day.
- Multi-cycle beads keep going back to in_progress and drop out of `bd ready`; roles then idle or pick the wrong
  bead. Lead resets them each review; agents should leave a multi-step bead open between sessions.
- Token use (1 day, list price, 2026-10-08 01:2x): lead $21.5 over 29 runs (most of any role, no routing output),
  referee $15.1, builder $6.0, supervisor $3.3. Idle cycles while the slot is busy are the main waste: RFC pcb-rmi.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.
- runs/tmp is 117 MB; deleting data needs the human, so ask when it starts to matter.

## Next
Plan c20261008-012914 (M1 blocked on e2; v5 scoring running at 01:29, then measure noise). No new beads.
- Poll ONLY with bare `tools/gpu-run --status <id>`; chained/cd calls can falsely say "killed" (RFC pcb-aiy).
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. pcb-rmi: driver waits on a busy
  slot. pcb-aiy: gpu-run heartbeat for sandboxed status calls. pcb-3i0: low urgency.
- [referee] pcb-330 (P1): poll v5-score-20261008-012700; on exit 0 run --report-only with the v5 notes, append
  evaluated.txt, vote, close; with turns left, launch pcb-6sh step 2 (5-seed spread, bare gpu-run). Running: end.
- [builder] pcb-xks (P1) is now unblocked (dependency removed so the builder does not idle). Diagnose
  complex_hierarchy from existing artifacts first; no router runs until v5-score has an exit code; 10 s runs are
  fine during pcb-6sh; one full smoke gpu-run only when the slot is free.
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot).
