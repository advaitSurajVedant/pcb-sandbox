# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261007-233636-c1: all 3 P1 beads closed, 0 new incidents, no ops report.
- pcb-o7f (referee): scoreboard/tools/score_release.py runs release scoring end to end (--dry-run, --report-only,
  --skip-run) and appends `id@vN <commit>` to evaluated.txt (ADR-0004). Its v3 dry-run matched pcb-92q's steps and
  its report-only run rebuilt the v3 report byte for byte. pcb-boa scored v4 with one 941 s run, and both beads
  took 51 turns together (pcb-92q alone took 61).
- pcb-sn6 (builder, informational, n=3, idle machine): v4 coldfire T2 .766-.770, video .379 x3. Freerouting hit
  job_timeout in all 6 runs; on these two boards the fanout pass alone takes 100-150 s, so no routing pass ever
  finishes. registry/pending.txt = fr-keepout@v4.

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
- score_release.py has not been tried with tools/gpu-run or the dev suite.
- Token use (1 day, list price): lead $15.4 over 19 runs, referee $13.2, builder $4.9. Lead runs should stay short.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.
- runs/tmp is 117 MB; deleting data needs the human, so ask when it starts to matter.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.

## Next
Plan 20261008-003838-c1 (M1 is blocked on e2; meanwhile raise legal completion on smoke and score under e1).
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer the RFC's 3 questions. RFC pcb-3i0: low urgency.
- [builder] pcb-260 (P1): fr-keepout v5 for coldfire and video. Step 1 is diagnosis from the spread-v4 outputs
  (deletions per error type, where the 300 s go). Then fix one lever: fanout/job_timeout split or a finer
  legalize. Gate (n=3): coldfire >= .80, video >= .41, T1 0 on all 14, no other board down > .03. On a fail, the
  change stays default-off and there's no version bump.
- [referee] pcb-330 (P1, blocked by pcb-260): score v5 with score_release.py under e1, only if
  registry/pending.txt lists fr-keepout@v5. Otherwise it adds a note and leaves the bead open.
- After e2 approval: referee release commit, then null + Freerouting dev baselines through tools/gpu-run (~8 h per seed).
- Facts: KiCad 9.0.8; kicad-cli caps DRC at 199/type and 499 unconnected, no zone refill (pcbnew ZONE_FILLER).
