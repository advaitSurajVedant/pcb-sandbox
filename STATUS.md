# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. The human accepted e2 on 2026-10-08 (ec94c66, eval/VERSION e2, ADR-0005); release: pcb-ahp.
Cycle 20261008-070438-c1: 2 beads closed (pcb-bqr, pcb-4my), 0 new incidents, no ops report, worktree removed.
- Builder shipped v12 (735d2d3): lexicographic reroute gate, RESERVE_S 60, 20 s margin. Its informational check
  said carte_test 15; the referee counted 53 (see Results). v12 is REJECTED; the baseline file stays v11.
- Referee filed pcb-ee6 (builder, P1): v13 gate must score rounds after the evaluator's prune and zone strip.

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-baselines.md, 2026-10-08-smoke-v1-fr-keepout-v{4..12}.md)
- fr-keepout v12 (735d2d3): mean T2 .8932, T1 0, T0 failures 0, clean 3/14, T3 .143, 629 vias. vs v11 REJECT
  (1-3-10, T2 delta -.0172, CI [-.0487, -.0004]). carte_test 15 to 53 unconnected (T2 .915 to .701): the gate took
  [0,14,1] and the 1 was starved_thermal, so the evaluator stripped the GND fill. interf_u T3 still 1 (missed).
  video 280 to 228.5 s (target met) but ran no reroute round: 571 to 594 (-.016). coldfire 267 to 232 s.
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v11 (a15f715), best so far: T0 failures 0, total T1 0, mean T2 **0.9105** (v10 .9092, a gain within
  noise), clean pass 3/14, mean T3 0.071 (same), 644 vias. vs null: inconclusive 14-0-0. vs FR: inconclusive
  9-5-0 (same 5 losses: T5 runtime on 3 trivial boards, wl on custom_pads_test, sonde_xilinx T2). No regressions.
- v11 vs v10: video unconnected 593 to 571 (gate uncapped); no-op skip cut trivial boards to 4-5 s (FR 3.2-3.6 s,
  T5 losses remain). v11 runtime: video 280.4 s (19.6 s margin), coldfire 266.9 s, stickhub 226 s, interf_u 177 s.
- Spread (pcb-6sh): single-run T2 deltas under **0.01** are noise (0.03 on coldfire/video if load-flagged).
- Earlier: v10 .909, v9 .908, v8 .905, v7 reject (HEAD-only op), v6 .858, v5 .853, v4 .826, v3 .772.

## Risks
- dev-v1 sources are git-ignored data/boards/ files (RFC Q2 unanswered, ADR-0005): any builder write there voids
  dev. Guard: builder rule + referee restore copy in runs/referee/dev-v1-sources/.
- Time margin: video is at 280 s of 300 s (6.5%). Dev boards larger than video could hit 300 s and lose T0.
- Reroute gates must count unconnected as the referee does: an error type the evaluator strips (starved_thermal)
  turns "-1 unconnected" into "+38" (v12). Rejecting all error-adding rounds (v11) is also wrong (T2 before T3).
- One-run builder checks miss gate paths: its carte_test row (referee-style, 15) never produced a [0,14,1] round,
  so the flaw showed only in the countable run. Gate changes need a unit test on the decision (pcb-ee6).
- Builder verifies from runs/wt/e1-builder-<task> and removes it when done (it did so for vgt). Referee bullet 17
  (runs/referee/check_eval_attrs.py) catches HEAD-only eval/ uses before launch.
- gpu-run must be called bare, for launch, --status and --report-only. Wrapped calls die or falsely say "killed" (pcb-aiy).
- Background runs (& or run_in_background) die with the session. Builder runs one board per foreground call.
- Seeds are inert (pcb-4ba): spec `seeds` lists are repeat counts. The noise comes from the wall-clock cutoff.
- Dev is synthetic-heavy (90/97 from one family); dev sources are git-ignored, so any regeneration makes dev fail
  closed. pcb-c80 recommends frozen copies under eval/suites/ (5.1 MB).
- One runner slot (PCB_MAX_GPU_JOBS=1); smoke ~22 min now; dev baselines (~8 h/seed) would hold it a day.
- Detached jobs finishing in another role's step get their scoreboard/ writes reverted (pcb-kak); in-step waits
  avoid it (0 reverts in the last five cycles).
- Lead is the costliest role ($35 of $76 list, 1 day, 49 runs). Keep reviews short. Referee re-codes a
  per-version compare every score (pcb-zwy scripts it).
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.

## Next (PLAN c20261008-074121: e2 release and dev baselines before more router tuning)
- [referee] pcb-ahp (P0, this cycle): score-neutral e2 release edits, 97/97 dev hashes, restore copy of sources.
- [referee] pcb-lx6 (P0, after ahp): null on dev + smoke (foreground), FR on dev via bare gpu-run (detached,
  publish with --report-only), synth vs GitHub split in reports. Then FR smoke under e2 if the slot is free.
- [builder] pcb-ee6 (P1): v13 gate scores rounds after prune + zone strip, unit test on the decision; never write
  to data/boards/<dev id>/. Score v13 on smoke under e2 after the release.
- Next PLAN: score v11 (or v13 if better) on dev + smoke under e2: first chance to promote over null.
- Later: [referee] pcb-zwy (compare script), [builder] pcb-0s5 (video throughput, run card first).
- T2 levers (best v11 .9105): video 571/1458 unconnected (up to +.028), ~50 post-FR connections on 4 mid boards.
- [human] driver RFCs open: pcb-kak, pcb-rmi, pcb-aiy, pcb-3i0, pcb-4lv.
