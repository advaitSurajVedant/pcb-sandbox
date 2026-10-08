# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-040256-c1: 2 beads closed (pcb-bcv, pcb-jp6), 0 new incidents, no ops report.
- Builder shipped v9 (9146598): a second, DRC-gated Freerouting pass (up to 3 rounds) reroutes around protected
  wires and starved keepouts. e1 ops only. The builder wrote no handoff for pcb-bcv (close reason only) and left
  its verification worktree at runs/wt/e1, which blocked the referee preflight (moved, playbook bullet 19).
- Referee scored v9 in-step (bullet-17 op check clean, 20 min, nothing reverted). Result below.

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-baselines.md, 2026-10-08-smoke-v1-fr-keepout-v{4..9}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v9 (9146598), new best: T0 failures 0, total T1 **0**, mean T2 **0.908** (v8 .905), clean pass 3/14,
  mean T3 0.71 (v8 1.14), 640 vias. vs null: inconclusive 14-0-0. vs FR: inconclusive 9-5-0 (same losses as v8:
  T5 runtime on 3 trivial boards, wl on custom_pads_test, sonde_xilinx T2 .939 vs .955). Smoke can't promote.
- v9 gains (unconnected, v8 to v9): mixer 14 to 11, coldfire 57 to 53, pic 8 to 7, carte 15 to 14, interf_u 14 to 13.
  Unchanged: stickhub 23, sonde 4, flat 3 (the reroute found nothing starved there; losses come from the first
  Freerouting pass or its import). track_dangling 6 to 0. Only T3 left: stickhub 10 solder_mask_bridge.
- v9 runtime: suite 1174 s (v8 700 s). Max board 269 s video, 266 s coldfire of 300 s. Small boards double because the
  reroute runs export/FR/import/DRC (4-5 s) even when there is nothing to do.
- Video reroute is blind: its gate reads KiCad's capped unconnected count (499); the referee counts 593 (pcb-3mq).
- Spread (pcb-6sh): single-run T2 deltas under **0.01** are noise (0.03 on coldfire/video if load-flagged).
- Earlier: v8 .905, v7 reject (HEAD-only op "refill"), v6 .858, v5 .853, v4 .826, v3 .772, v1 rejected vs FR.

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted and dev baselines can't start.
- Time margin is about 10% on the biggest smoke boards. Dev boards larger than video could hit 300 s and lose T0.
- Builder must keep verifying from an e1 worktree, under its own name (runs/wt/e1-builder-*), and remove it when
  done. Referee bullet 17 (runs/referee/check_eval_attrs.py) catches HEAD-only eval/ uses before launch.
- gpu-run must be called bare, for launch and --status. Wrapped launches die; wrapped --status falsely says
  "killed" (pcb-aiy).
- baselines/fr-keepout-smoke-v1.json holds v9, which is right for now, but a future reject would overwrite it (pcb-r6i).
- Seeds are inert (pcb-4ba): spec `seeds` lists are repeat counts. The noise comes from the wall-clock cutoff.
- Dev is synthetic-heavy (90/97 from one family); dev sources are git-ignored, so any regeneration makes dev fail
  closed. pcb-c80 recommends frozen copies under eval/suites/ (5.1 MB).
- One runner slot (PCB_MAX_GPU_JOBS=1); smoke ~20 min now; dev baselines (~8 h/seed) would hold it a day.
- Detached jobs finishing in another role's step get their scoreboard/ writes reverted (pcb-kak); in-step waits
  avoid it (0 reverts in the last four cycles).
- Lead is the costliest role today ($32.3 of $69.8 list, 45 runs; referee $23.4, builder $9.1). Keep reviews short.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.

## Next
- T2 is lowest (mean .908). v9 loss pools: video 585 + coldfire 48 unrouted by Freerouting (time-bound);
  about 70 lost after Freerouting, the largest single one stickhub (16, evaluator prune for 10 solder_mask_bridge).
- [builder] pcb-vgt (P1): stickhub mask-bridge fix as v10, verify in runs/wt/e1-builder-vgt, 4 boards.
- [referee] pcb-ubg (P1, blocked on vgt): score v10 under e1, in-step wait. Otherwise pcb-r6i (P2).
- [builder] pcb-3mq (P2, after vgt): uncapped reroute gate (video blind at 499) and a no-op skip (T5 losses).
- Later: video Freerouting throughput (first pass hits job_timeout 203 s), carte/interf_u starved losses.
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. RFCs open: pcb-kak, pcb-rmi, pcb-aiy,
  pcb-3i0, pcb-4lv.
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot), then rescore v9 on dev.
