# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. HEAD eval/ is ahead of e1 (refill op, make_dev, dev.json), so HEAD runs
stay informational. e2 (pcb-c80) still waits on the human: eval/VERSION is e1.
Cycle 20261008-020142-c1: 2 beads closed (pcb-6sh, pcb-4ba), 0 new incidents, no ops report.
- Referee waited in-step for both jobs, so nothing was reverted: pcb-6sh spread report, then v6-score (exit 0 at
  02:40) with report and evaluated.txt. The step hit its limit before closing pcb-8tu, so pcb-8tu is reopened for
  notes and close only (no rerun).
- Builder skipped pcb-q5i (P1) again and did pcb-4ba (P3): it trusted a non-bare "killed" status. pcb-4ba: Freerouting
  2.4.1 has no seed option, so info now records seed_inert (4b9643e). pcb-q5i note: the gate is OPEN, do it all now.
- Slot is free. No job running.

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-baselines.md, 2026-10-08-smoke-v1-fr-keepout-v{4,5,6}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test copper texts), mean T2 0.734, clean pass 3/14,
  mean T3 62.0, 1001 vias.
- fr-keepout v6 (router c2bf1ad), the best so far: T0 failures 0, total T1 **0**, mean T2 **0.858**, clean pass 3/14,
  mean T3 1.6, 636 vias. vs null: inconclusive 14-0-0. vs FR: inconclusive 8-6-0, gate holds. Smoke cannot promote
  (PROTOCOL §6): a dev run under e2 decides.
- v6 vs v5: only complex_hierarchy changed, .705 -> .777 (power_layers_to_signal; now beats FR .688). video .595 ->
  .593 is within spread. No regressions. Still loses T2 to FR on sonde_xilinx (.939 vs .955), interf_u (.790 vs .795).
- Spread (pcb-6sh, informational HEAD eval, n=5 repeats, low load): coldfire T2 range .0037 (2/534 connections),
  video .0034 (5/1458). Referee threshold: single-run deltas under **0.01** on these boards are noise for
  load-controlled v5/v6-class runs; use 0.03 for load-flagged rows or candidates that change Freerouting time use.
- v5 (814e00c): mean T2 0.853. v4 (60a3d61): 0.826. v3 (b66262d): 0.772. v1 (b0a0669): rejected vs FR.

## Risks
- e2 waits on the human (pcb-c80). Until it is approved, nothing can be promoted and dev baselines can't start.
- Builder keeps reading a false "killed" from non-bare gpu-run --status and stalls 2 cycles on P1 work (RFC pcb-aiy).
  Gates in specs now name the job's exit_code file as well.
- Starved thermals strip a whole zone fill on 4 boards (~110 connections, ~+.05 mean T2): pcb-q5i, still unstarted.
- Seeds are inert (pcb-4ba): spec `seeds` lists are repeat counts. The noise comes from the 203 s wall-clock cutoff.
- v6 traded vias for completion (636 vs 453 in v4); median wl ratio .866. Fine by the order (T2 before T5).
- Dev is synthetic-heavy (90/97 boards from one family); dev sources live in git-ignored data/boards/ and any
  regeneration makes dev runs fail closed. Recommendation in pcb-c80: frozen copies under eval/suites/ (5.1 MB).
- One runner slot (PCB_MAX_GPU_JOBS=1); a smoke run ~12 min; dev baselines (~8 h/seed) would hold it a day.
- Two in-step job waits in one referee step (38 + 12 min) used up the step. One job per referee step from now on.
- Detached jobs finishing in another role's step get their scoreboard/ writes reverted (pcb-kak); in-step waits avoid it.
- Token use (1 day, 2026-10-08 01:2x): lead $21.5, referee $15.1, builder $6.0, supervisor $3.3. Idle cycles while
  the slot is busy are the main waste: RFC pcb-rmi.
- GitHub yield is low (7 boards / 51 repos). Synthetic L3+ and more GitHub boards come after e2.

## Next
- [builder] pcb-q5i (P1): spec rewritten c024729 with no gate. Step 1 diagnosis run card, step 2 fix in router/,
  v7 pending. Baseline v6 (carte .706, interf_u .790, cx .777, mixer .830). No gpu-run.
- [referee] pcb-8tu first and alone: notes rerun (--report-only --notes) and close. No new run, ~10 turns.
- [referee] pcb-e4s (blocked on pcb-q5i): score v7 on smoke-v1 under e1, one job, wait in-step; skip to next
  step if pcb-8tu took over 15 turns; close as not needed if no fr-keepout@v7 is pending.
- [human] pcb-c80: approve e2 (commit eval/VERSION), answer its 3 questions. pcb-kak, pcb-rmi, pcb-aiy, pcb-3i0 open.
- Later: video (.593) is time-bound (FR leaves ~585/1458 unrouted at 203 s); stickhub loses 30 to mask bridges.
- After e2 approval: release commit, then null + FR dev baselines (~8 h/seed, one slot).
