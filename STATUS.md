# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-065044-c1: 1 bead closed (pcb-r6i), 0 new incidents, no ops report. No new score.
- Builder (pcb-bqr) stopped after 25 turns / 104 s: the v12 gate code is in HEAD 3c56bf6 but is unverified, and
  the spec still says v11. Its background tools/q subset run died with the session (no results). I reopened bqr.
- Referee: v12 was not pending, so it did pcb-r6i. Baselines are now versioned (<id>-vN-smoke-v1.json, v1..v11
  saved), and score_release replaces the unversioned file only if the run beats the incumbent (T2 by more than .01).
  Replay: v11 ties v10 under that rule. The file keeps v11 (no restore).

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-baselines.md, 2026-10-08-smoke-v1-fr-keepout-v{4..11}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v11 (a15f715), best so far: T0 failures 0, total T1 0, mean T2 **0.9105** (v10 .9092, a gain within
  noise), clean pass 3/14, mean T3 0.071 (same), 644 vias. vs null: inconclusive 14-0-0. vs FR: inconclusive
  9-5-0 (same 5 losses: T5 runtime on 3 trivial boards, wl on custom_pads_test, sonde_xilinx T2). No regressions.
- v11 vs v10: video gate now uncapped (before 591, not 499), unconnected 593 to 571 (T2 .593 to .608).
  The no-op skip fired on 5 boards: trivial boards 8-10 s to 4-5 s, but FR still takes 3.2-3.6 s, so the T5 losses
  remain. pic_programmer 7 to 6. Misses: interf_u T3 still 1 (track_dangling), 127 to 177 s. carte_test 14 to 15
  (within noise) and 46 to 85 s: the "errors <= pre-round" gate rejected all 3 rounds.
- Runtime: video 280.4 s (19.6 s margin), coldfire 266.9 s, stickhub 226 s, interf_u 177 s.
- Spread (pcb-6sh): single-run T2 deltas under **0.01** are noise (0.03 on coldfire/video if load-flagged).
- Earlier: v10 .909, v9 .908, v8 .905, v7 reject (HEAD-only op), v6 .858, v5 .853, v4 .826, v3 .772.

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted and dev baselines can't start.
- Time margin: video is at 280 s of 300 s (6.5%). Dev boards larger than video could hit 300 s and lose T0.
- Reroute gates that reject rounds for added errors trade T2 for T3, which is backwards (carte_test, pcb-bqr).
- Builder "informational" claims can miss on the countable run (interf_u T3). Check against referee DRC in e1.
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

## Next (plan c20261008-070438)
- T2 is still lowest (mean .9105). The levers from the v11 results stand: video 571/1458 unconnected (up to +.028),
  a post-FR gap of about 50 connections on 4 mid boards (up to +.016), coldfire 53.
- [builder] pcb-bqr (P1, description rewritten): the gate code is in HEAD. Verify carte_test, interf_u (fix the
  dangling track) and video one board per foreground call in runs/wt/e1-builder-bqr, copying each row to
  runs/builder/. Then spec v12, pending, run card, worktree removed. No builder full smoke run.
- [referee] pcb-4my (P1): score v12 if pending (--router-commit = HEAD at step start, read summary.baseline);
  otherwise pcb-zwy (P2, compare tool).
- [builder] pcb-0s5 (P2, after bqr): video throughput, diagnosis in a run card first, ships v13.
- [human] pcb-c80: approve e2 (commit eval/VERSION) and answer its 3 questions. Driver RFCs open: pcb-kak,
  pcb-rmi, pcb-aiy, pcb-3i0, pcb-4lv.
- After e2 is approved: the release commit, then null + FR dev baselines (~8 h/seed, one slot), then rescore v10 on dev.
