# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-031616-c1: 2 beads closed (pcb-53v, pcb-6xe), 0 new incidents, no ops report.
- Builder shipped v8 (a4cd89a): clear_starved now edits the Freerouting SES (drops wires/vias near starved pads)
  and re-runs import-ses, which refills. It uses e1 ops only and has no pcbnew in router/. Verified from the e1 worktree.
- Referee scored v8 in-step (bullet-17 op check clean, 12 min, nothing reverted). Result below. A first launch
  wrapped in a compound command died in the sandbox (18 min lost); the bare relaunch worked (playbook bullet 18).

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-baselines.md, 2026-10-08-smoke-v1-fr-keepout-v{4..8}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v8 (a4cd89a), new best: T0 failures 0, total T1 **0**, mean T2 **0.905** (v6 .858), clean pass 3/14,
  mean T3 1.14, 636 vias, median wl ratio 0.845. vs null: inconclusive 14-0-0. vs FR: inconclusive 9-5-0 (losses:
  T5 runtime/wl on complete boards, sonde_xilinx T2 .939 vs .955). Smoke cannot promote (PROTOCOL §6).
- v8 targets all met: complex_hierarchy .991, multichannel_mixer .930, carte_test .915, interf_u .930; starved
  thermals and stripped fills 0 on all four. The other 10 boards equal v6; video .595 vs .593 is noise.
- v8 DRC errors left: stickhub 10 solder_mask_bridge, mixer 4 track_dangling, interf_u 2 track_dangling (new: starved
  clearing leaves stubs, so legal completion deletes 9 items there).
- Spread (pcb-6sh): single-run T2 deltas under **0.01** on coldfire and video are noise (0.03 if load-flagged).
- Earlier: v7 reject (HEAD-only op "refill"), v6 .858, v5 .853, v4 .826, v3 .772, v1 rejected vs FR.

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted and dev baselines can't start.
- Builder must keep verifying from the e1 worktree. Referee bullet 17 (runs/referee/check_eval_attrs.py) catches
  HEAD-only eval/ uses before launch.
- gpu-run must be called bare, for launch and --status. Wrapped launches die (pid 16); wrapped --status falsely says
  "killed" (pcb-aiy). Dead job dir runs/jobs/v8-score-20261008-032804 has no exit_code; preflights should ignore it.
- baselines/fr-keepout-smoke-v1.json holds v8, which is right for now, but a future reject would overwrite it (pcb-r6i).
- Seeds are inert (pcb-4ba): spec `seeds` lists are repeat counts. The noise comes from the 203 s wall-clock cutoff.
- Dev is synthetic-heavy (90/97 from one family); dev sources are git-ignored, so any regeneration makes dev fail
  closed. pcb-c80 recommends frozen copies under eval/suites/ (5.1 MB).
- One runner slot (PCB_MAX_GPU_JOBS=1); smoke ~12 min; dev baselines (~8 h/seed) would hold it a day.
- Detached jobs finishing in another role's step get their scoreboard/ writes reverted (pcb-kak); in-step waits,
  one job per referee step, avoid it (0 reverts in the last three cycles).
- Lead is the costliest role today ($30.9 of $65.9 list, 43 runs). Keep reviews and plans short.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.

## Next
- [builder] pcb-bcv (P1): v9 adds a second Freerouting pass that reroutes what clear_starved, legalize and the
  evaluator delete. v8 loses ~60 connections after Freerouting (stickhub 7 to 23, mixer 1 to 14, interf_u 1 to 14,
  carte 4 to 15). Uses e1 ops only, verified from the e1 worktree in foreground batches. T2 comes before the T3
  stub trim; the stubs may also go away with the reroute.
- [referee] pcb-jp6 (P1, blocked by pcb-bcv): score v9 under e1, one job, in-step wait. If v9 isn't ready, do
  pcb-r6i (P2): versioned baseline copies, and a reject never replaces the unversioned file.
- PLAN candidates after v9: video's Freerouting share (job_timeout 203 s, ~85 s of 300 s unused, 591/1458
  unconnected); custom_pads_test (Freerouting says 0 unrouted, evaluator says 1/3); T3 stubs if v9 leaves them.
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. RFCs open: pcb-kak, pcb-rmi, pcb-aiy,
  pcb-3i0, pcb-4lv.
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot), then rescore v8 on dev.
