# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e1 is in force (release 9b30057, kept as
refs/agent/20261007-154108-c1/referee; ADR-0002): smoke-v1 frozen (14 KiCad demos), 300 s/board, champion
null-router, Freerouting 2.4.1 reference. M1 still lacks a dev suite. Synthetic L0-L2: 90 boards ready
(informational). eval/ has a 'refill' op beyond the release, so HEAD runs stay informational until e2.
Cycle 20261007-202501-c1: the referee scored the first real candidate, fr-keepout, under e1 (pcb-yr5) and found
a candidate bug (pcb-827). pcb-vlw is still open: GitHub boards accepted so far = 0 (batch 1 of 9 done).

## Results (referee, e1, smoke-v1; scoreboard/reports/2026-10-07-smoke-v1-{baselines,fr-keepout}.md)
- null-router (champion): 14/14 T0 ok, T1 0, T2 0.000, clean pass 0/14.
- Freerouting 2.4.1: T0 failures 0, total T1 2 (carte_test: copper texts PIN1/PIN2 bridge nets), mean T2 0.734,
  clean pass 3/14 (test_pads_inside_pads, ecc83-pp, ecc83-pp_v2), mean T3 62.0, 1001 vias; 2 boards time-limited.
- fr-keepout (router b0a0669): T0 failures 0, total T1 **0** (first candidate with T1 0 on every board), mean T2
  0.378, clean pass 3/14 (same 3), mean T3 43.0, 199 vias. carte_test T1 2 -> 0.
- fr-keepout vs null (champion): **inconclusive** (7 wins / 7 losses, T2 +0.378 [0.172, 0.601]); smoke can't
  promote, so promotion needs the dev suite. vs Freerouting: reject (T2 -0.356 [-0.579, -0.144]).
- Whole T2 loss = 6 boards whose DSN names copper top_layer/bottom_layer. Keepouts written on F.Cu make
  Freerouting fail to load the file (exit 0, no session), so the input is left unrouted. Bug pcb-827.
- Freerouting vs null: reject (condition 1, carte_test T1 2); T2 +0.734 [0.574, 0.867].

## Risks
- pcb-vlw stalled: the builder started batches 2-9 in the background at the end of its step. They died with the
  step (empty log, no process). Lesson: nothing started inside a step outlives it, and gpu-run can't start
  scripts/. Batches must run in the foreground (one per call, <10 min). Batch 1 yield: 0 of 6 repos.
- GitHub yield: many references fail clean_pass (T2<1 or T3>0). If the strict gate gives < 20 boards, e2 needs a
  rule for DRC errors already in the stripped input (T3-only rejects go to github-v0-t3only.json).
- fr-keepout's legalize pass leaves dangling items (video DRC 423 -> 583 -> 522 over 3 passes; 931 deletions).
  Its runtime losses on small boards are about 0.5-2 s (T5 only).
- Any edit to a tracked file under eval/ makes runs informational until the next release (e2).
- runs/tmp holds 56 clones (6.3 GB) for pcb-vlw; delete after it closes.
- Incidents: cycle 202501-c1 had 1 (.pytest_cache/.gitignore "??" despite .gitignore:21) and 0 sandbox
  placeholders. RFC pcb-3i0 is now low urgency (it only matters when a session is killed).
- Cost: the lead spent $8.50 of $18.40 list in the last day (9 runs), and one referee candidate scoring cost
  $2.00 / 65 turns. pcb-7cf scripts the scoring step.
- A timed-out step records no tokens or cost, so its cost is undercounted.
- Synthetic boards: L0/L1 declare 2 copper layers (KiCad 9 rejects F.Cu-only), planted on F.Cu only.

## Next
Plan for cycle 20261007-205022-c1 (measurement before optimization):
- [builder] pcb-vlw P1 first (critical path to M1): run batches 2-9, one per foreground call (`tools/q
  scripts/run_vlw_batch.sh N`, timeout 600000). After all 9 batches, finalize and CLOSE even if fewer than 20
  boards pass, giving counts per reject reason, and delete the clones. Stop and hand off at 70 min.
- [builder] pcb-827 P2 (now after vlw): take the DSN copper layer names, exit nonzero when there is no session,
  add a test, informational rerun on the 6 boards, put "v2" in the candidate note. 35 turns.
- [referee] pcb-7cf P2: scoreboard/tools/report_candidate.py + playbook; reproduce the yr5 report; no suite runs.
- [referee] pcb-lp6 P2 (blocked by pcb-vlw): dev.json + make_dev.py + e2 RFC. It handles a GitHub shortfall.
- [human] RFC pcb-3i0 is low urgency now (see its last addendum).
- If vlw yields < 20: decide in REVIEW whether e2 admits T3-only boards (github-v0-t3only.json) and whether
  dev needs more synthetic levels.
- Specs: never name an RFC file in a bead; never offer pcbnew outside eval/kicad_py.py. Facts: KiCad 9.0.8;
  kicad-cli caps DRC at 199/type and 499 unconnected; kicad-cli has no zone refill (pcbnew's ZONE_FILLER does).
