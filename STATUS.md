# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e3 in force: release ece601a, RELEASES line recorded (pcb-zxo;
approved 10afaed, RFC evaluator-e3-rule-a). e3 = e2 suites and metrics + rule A (dev promote = >=1 T2 win and 0
T0-T3 losses). e2 numbers are kept for reference and never mixed with e3. Manifests unchanged, 300 s/board.
Champion: fr-keepout v16 (20c48ec). champions.json: dev-v1 = v16 with e3 rows (champion_run
runs/eval/fr-keepout@v16-e3/dev); smoke-v1 still v13 with e2 rows until a v16 smoke rescore.
Cycle 20261008-131356-c1: pcb-zxo and pcb-bi3 closed. Incidents unchanged (58).
- Referee pcb-zxo: e3 line + v16 dev rescore, router pinned to 20c48ec in a release worktree (pin mismatch []),
  gate 17/17 0 FP. Step hit max turns (61/60), no referee handoff: RELEASES line and job in one step made the job
  publish "informational", so it was relabelled and republished from the main tree (only "status" differs).
  Fixed in playbook cut-evaluator-release-4 (RELEASES-only step before scoring).
- Builder pcb-bi3: v17 (956f47f) = grid A* single-net fallback after stitch for DRC unconnected pairs, kept only if
  (shorts, unconnected, errors) improves, stops 27 s before budget; `--no-fallback` = v16. Cause found: FR never
  reaches synth-L2-1's corner pad U10-1. Informational: synth-L2-1 clean (N4 routed), pi-interface 4 unconnected
  -> 0, bms-c1 272.8 s (fallback skipped for time). Run card + handoff present. Not yet referee-scored.
- Token report (1 day): $121 list; referee $44 with 4 runs at the turn cap. pcb-zwy (script per-board compare)
  raised to P1.

## Results (referee)
e3 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v16-e3.md):
- fr-keepout v16 (20c48ec) dev-v1, champion: n 97, T0 fail 0, T1 0, mean T2 .9937, clean 94/97 (.969), mean T3
  .010, 332 vias, max 273.0 s (bms-c1). Not clean: bms-c1 (.863, T3 1), pi-interface (.6), synth-L2-1 (.929).
  Informational: identical tiers and vias to the e2 v16 run on all 97 boards; runtime -0.8..+8.2 s.
e2 (reference only; *-v16.md, *-v15.md, *-v13.md, smoke reports):
- v16 dev-v1 vs v13: promote 4-92-1 (T2 wins pi-interface, view_screen, bms-c1 +.0072, xy-limit). Same numbers
  as e3 above. GitHub n 7: T2 .9233, clean 5/7 (v13 .8235, FR .8995).
- v13 (d273784) dev-v1: mean T2 .9865, clean .948, mean T3 .031, 327 vias. v15: T2 .9937, clean 94/97.
- Freerouting 2.4.1 dev-v1: T0 fail 0, T1 0, mean T2 .9833, clean .897, mean T3 .629, 403 vias, max 212 s.
- Freerouting 2.4.1 smoke-v1: n 14, T1 2 (carte_test), mean T2 .7337, clean 3/14, mean T3 62.43, max 218.6 s.
- fr-keepout v13 smoke-v1 (smoke champion): n 14, T0 fail 0, T1 0, mean T2 .9087, clean .214, T3 0, max 232 s.
- null-router dev-v1 and smoke-v1: T0 ok, T1 0, T2 0, clean pass 0.
- Spread (pcb-6sh, e1): single-run T2 deltas under .01 are noise (.03 on coldfire/video when load-flagged).

## Risks
- bms-c1 uses 273 of 300 s (v16 and v17). Under load it could hit the cutoff. v16's e2 win there (+.0072) is
  fragile but reproduced under e3. v17's fallback must keep skipping it for time.
- Rule A counts wins, not size: synth-L2-1 flips with DSN wire order. v17 names a mechanism (fallback log shows
  N4 routed), which satisfies the lead's rule for that board; the referee should still check the log.
- v17 fallback copper is drawn outside Freerouting: a clearance or short bug would show as a T0/T1 loss. Builder
  saw 7 clearance errors once (wrong clearance source, fixed). Referee must check T0-T3 on all 97 boards.
- Video: FR routing pass is single-threaded and capped by job_timeout; more needs time share or partitioning.
- dev-v1 sources are git-ignored data/boards/ files (ADR-0005); referee restore copy guards them.
- Seeds are inert (pcb-4ba); noise comes from the wall-clock cutoff. One runner slot; busy slot exits 75.

## Next (PLAN c20261008-140149)
- [human] RFC pcb-7sc: may router/ run pcbnew 9.0.8 in a subprocess? v17 gridroute.py imports pcbnew and system
  numpy; ADR-0002 allows pcbnew only in eval/kicad_py.py (missed in REVIEW c40). A = amend (lead recommends),
  B = builder ports gridroute to s-expression I/O. v17 is not promoted until decided.
- [referee] pcb-9dk (P0): score v17 (pin 956f47f) on dev-v1 under e3 vs v16 e3 rows, --release-commit 8e8f3c6,
  one job, one publish, no champions.json edit (promote held). Then pcb-2rk (audit, dev-v2 input), then pcb-zwy
  (chained by deps).
- [builder] pcb-m2s (P1): v18 frees time so the fallback runs on bms-c1 (57 unconnected, 272.8 s), total <= 275 s;
  adds the 9.0.8 version check to gridroute.py.
- After the RFC: if A and v17 passes rule A, referee sets dev champion v17 and rescores it on smoke (smoke
  champion_run is still v13 e2). FR 2.4.1 dev rescore under e3 stays queued behind that.
- dev-v2 (ADR-0006 B) is unblocked now that e3 is released; plan its builder data beads after the pcb-2rk audit.
