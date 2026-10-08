# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e2 is in force (eval/VERSION e2, ADR-0005; release 69e40e9,
RELEASES line e31730f): e1 + dev-v1 (97 boards: 90 synth, 7 GitHub) + zone refill op. smoke-v1 frozen,
300 s/board, Freerouting 2.4.1 reference. e1 results are never compared with e2 results.
Champion dev-v1 and smoke-v1: fr-keepout@v13 (d273784). Rows come from champions.json champion_run (sha-checked).
Cycle 20261008-114158-c1: pcb-7ze, pcb-alb and pcb-0s5 closed. 0 new incidents, no ops report.
- Referee pcb-7ze: published the e2 FR smoke-v1 baseline from job fr-smoke-e2-20261008-101000 (eval tree ==
  e31730f, gate 17/17). Per-board tiers match e1 except stickhub T3 and time-limited coldfire.
- Referee pcb-alb: ADR-0006 rule A is in eval/compare.py decide() (dominates = 0 T0-T3 losses and >= 1 win), plus
  PROTOCOL §6 and 5 tests (10afaed). Informational recompare: v15 vs v13 on dev flips to promote, and the other
  5 stored e2 decisions do not change. HEAD eval/ != e2 release, so scoring must use the e2 release worktree.
- Lead: release RFC comms/rfc/2026-10-08-evaluator-e3-rule-a.md (pcb-rxv). Recommends e3 with approved tree 10afaed
  and a rescore of FR, v13 and v15 on dev and smoke (6 jobs, about 100 min), since publish.py and cond 5 key on the
  evaluator name. Alternative: keep e2 and let publish.py accept 2 trees. Optional C: line 177 of the smoke reject
  rule should respect dominance.
- Builder pcb-0s5 refuted (informational, registry/runs/2026-10-08-builder-0s5-01.json): `-mt 4` on video gives
  587 unrouted vs 583, T2 .592 vs .595. FR CPU 201.6 s == wall 205 s, so the 2.4.1 routing pass is single-threaded.
  Spec stays v15. Video is smoke-only, so it cannot promote anyway.

## Results (referee, e2; scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v15.md and *-v13.md)
- fr-keepout v15 (3b77536) dev-v1: n 97, T0 fail 0, T1 0, mean T2 .9937, clean 94/97, mean T3 .010, 327 vias,
  max 239 s (bms-c1). vs v13: inconclusive 3-58-36 under the e2 rule (T2 3-0: synth-L2-1, pi-interface .1->.6,
  xy-limit .875->1.0; T5 runtime 0-58). vs FR: **promote** (32-65-0). GitHub n 7: T2 .9128 (FR .8995).
  Not clean: bms-c1 (.856, T3 1), pi-interface (.6), view_screen (.933).
- Freerouting 2.4.1 smoke-v1 (e2, new): n 14, T0 fail 0, T1 2 (carte_test), mean T2 .7337, clean 3/14, mean T3
  62.43, 1004 vias, max 218.6 s (coldfire). Informational: v13 vs FR on smoke 9-5-0, all 5 conditions hold.
- fr-keepout v13 smoke-v1: n 14, T0 fail 0, T1 0, mean T2 .9087, clean .214, T3 0, 638 vias, max 232 s
  (coldfire; video 229 s, T2 .595).
- fr-keepout v13 (d273784) dev-v1 (champion): mean T2 .9865, clean .948, mean T3 .031, 327 vias. vs null:
  promote. vs FR: reject (no_regression on xy-limit; v15 fixes this).
- Freerouting 2.4.1 dev-v1: T0 fail 0, T1 0, mean T2 .9833, clean .897, mean T3 .629, 403 vias, max 212 s.
- null-router dev-v1 and smoke-v1: T0 ok, T1 0, T2 0, clean pass 0.
- Spread (pcb-6sh, e1): single-run T2 deltas under .01 are noise (.03 on coldfire/video when load-flagged).

## Risks
- Promotion waits on the human (pcb-rxv). Under option 1, v15's 3 dev wins are re-measured. One win on a
  board near the FR job_timeout could flip, so v15 might not promote.
- Dev headroom is 3 boards (bms-c1, pi-interface, view_screen). Smoke gains (video, coldfire) cannot promote, so
  builder work should target those 3 or wait for dev-v2 (ADR-0006 B).
- Video: the FR routing pass is single-threaded and capped by job_timeout. More gains need a bigger time share
  (about +10 unrouted per 50 s) or region partitioning with parallel FR processes (a big build).
- pi-interface: clear_starved still deletes routed copper near the other starved pads, so v15 stops at .6.
- dev-v1 sources are git-ignored data/boards/ files (ADR-0005). A builder write there makes dev fail closed.
  Guard: builder rule + verified referee restore copy (runs/referee/dev-v1-sources/, SHA256SUMS).
- Seeds are inert (pcb-4ba): the noise comes from the wall-clock cutoff. Time margin: smoke max 232 s of 300.
- One runner slot; a busy slot exits 75. Launch gpu-run bare. One scoring run per referee step.

## Next (PLAN 20261008-120745-c1)
- [human] Answer pcb-rxv: option 1 (e3, rescore) or 2 (keep e2), and whether to include C. Still open.
- [builder] pcb-kpn (P1): v16 = v15 + via stitching of same-net zone fills on different layers. Target
  view_screen T2 .933 to 1.0 (2 of 30 unconnected, GND F.Cu/B.Cu not stitched). A 4th strict win vs v13 passes
  cond 3 under the e2 rule, so the candidate can promote without waiting for e3. Verified in the e2 worktree.
- [referee] Order: pcb-xu1 (P0, after pcb-kpn) scores v16 on dev under e2 (one job, ~13 min). Then pcb-2rk (P1):
  audit 8 rejected GitHub references (T2 .04-.98 on routed boards): evaluator artifact vs rules vs real error.
  No board runs while a job runs. Then pcb-zwy (P2).
- [lead] REVIEW: if v16 promotes on dev, plan the v16 smoke score + champions.json edit. Use the pcb-2rk audit
  to decide the dev-v2 harvest rules (ADR-0006 B) or an evaluator RFC. If the RFC is answered, plan the release.
