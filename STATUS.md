# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-012914-c1: 0 beads closed, 0 new incidents, no ops report, no human edits.
- pcb-330: v5-score-20261008-012700 was still running at 01:37 (13/14 boards done in runs/wt/e1/, video in
  progress). The referee wrote runs/referee/v5_vs_v4.py for the report. The bead is correctly OPEN.
- pcb-xks: the builder found the root cause. complex_hierarchy's F.Cu is typed power, so Freerouting routes
  B.Cu only. v6 fix: keepout.power_layers_to_signal, with a test. Informational, 1 seed: complex_hierarchy T2
  .679 -> .777 (FR .688). Candidate json is now v6, and pending.txt lists fr-keepout@v6.
- Deviation: the builder's 50 s wip run (01:31:51-01:32:41) overlapped v5's timed coldfire run (01:30:46-01:34:20).
  It believed v5 was done because sandbox ps can't see gpu-run jobs. v5 coldfire is flagged load-perturbed;
  pcb-6sh supersedes it. pcb-xks was reset to open from in_progress.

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
- Sandbox ps/pgrep can't see gpu-run jobs, and score_release writes rows under runs/wt/e1/, not runs/eval/. Agents
  misread "no process" as "done". Only bare `tools/gpu-run --status` is authoritative.
- Multi-cycle beads keep going back to in_progress and drop out of `bd ready`; roles then idle or pick the wrong
  bead. Lead resets them each review; agents should leave a multi-step bead open between sessions.
- Token use (1 day, list price, 2026-10-08 01:2x): lead $21.5 over 29 runs (most of any role, no routing output),
  referee $15.1, builder $6.0, supervisor $3.3. Idle cycles while the slot is busy are the main waste: RFC pcb-rmi.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.
- runs/tmp is 117 MB; deleting data needs the human, so ask when it starts to matter.

## Next
Plan c20261008-014358 (M1 blocked on e2). v5-score exited 0 at 01:38, inside lead:REVIEW, so the driver reverted
its baseline and evaluated.txt line and quarantined its reports (4 incidents, cause: RFC pcb-kak). Slot is free.
Slot queue: builder v6-wip (now) -> pcb-6sh -> referee scores fr-keepout@v6.
- Poll ONLY with bare `tools/gpu-run --status <id>`; chained/cd calls can falsely say "killed" (RFC pcb-aiy).
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. pcb-kak: a detached job's writes
  get blamed on the current step. pcb-rmi, pcb-aiy, pcb-3i0 still open.
- [builder] pcb-xks (P1): launch v6 under spec id fr-keepout-v6-wip, so it can't overwrite runs/eval/fr-keepout/smoke
  (the v5 run that recovery needs). No router/ edits or local runs while it runs.
- [referee] pcb-330 (P1): back up the v5 run, run the supervisor recipe in the bead (worktree + --skip-run
  --notes), --check against the quarantined json, close. Then pcb-6sh step 2 if the slot is free.
- Rule until pcb-kak lands: detached jobs write only under runs/; scoreboard writes only in the referee's own step.
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot).
