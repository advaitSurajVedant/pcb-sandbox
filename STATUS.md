# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e2 is in force (eval/VERSION e2, ADR-0005; release 69e40e9,
RELEASES line e31730f): e1 + dev-v1 (97 boards: 90 synth, 7 GitHub) + zone refill op. smoke-v1 frozen,
300 s/board, Freerouting 2.4.1 reference. e1 results are never compared with e2 results.
Champion dev-v1 and smoke-v1: fr-keepout@v13 (d273784). Rows come from champions.json champion_run (sha-checked).
Cycle 20261008-101610-c1: pcb-3t3 closed, plus pcb-p23 and pcb-f37 closed by the lead. 0 new incidents, no ops
report. eval/ == e31730f.
- Referee pcb-3t3: v15 vs v13 on dev is inconclusive. It dominates v13 on T0-T3 but has only 3 wins. It promotes
  over FR for the first time under e2 (details under Results).
- The lead found the cause (pcb-p23). With k <= 3 wins and 0 losses out of 97 boards, the bootstrap lower bound
  is 0, so condition 3 can never pass. Dev headroom is only bms-c1, pi-interface and view_screen. Video and
  coldfire are on smoke only, so work on them cannot promote. RFC comms/rfc/2026-10-08-dev-saturation-cond3.md
  (pcb-dsb) asks the human for (A) a "dominates on T0-T3 with at least 1 win" rule and/or (B) dev-v2 with hard
  real boards. pcb-f37 closed as not needed. Champion stays v13.
- The FR smoke job fr-smoke-e2-20261008-101000 finished with exit 0. It is not published yet (pcb-7ze).
- Builder pcb-0s5 step 1 (registry/runs/2026-10-08-builder-0s5-01.json): the v13 video run is one Freerouting
  pass of 205 s, 1345 -> 583 unrouted, cut by job_timeout. Hypothesis: `-mt 4` instead of 1. The bead is still
  in_progress (lease expired), and step 2 has not started.

## Results (referee, e2; scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v15.md and *-v13.md)
- fr-keepout v15 (3b77536) dev-v1: n 97, T0 fail 0, T1 0, mean T2 .9937, clean 94/97, mean T3 .010, 327 vias,
  max 239 s (bms-c1). vs v13: inconclusive 3-58-36 (T2 3-0: synth-L2-1, pi-interface .1->.6, xy-limit
  .875->1.0; T5 runtime 0-58, +0.43 s/board; failed 3_improves only). vs FR: **promote** on all 5 conditions
  (32-65-0). GitHub n 7: T2 .9128 (FR .8995), clean 4/7. Not clean: bms-c1 (.856, T3 1), pi-interface (.6),
  view_screen (.933).
- fr-keepout v13 smoke-v1: n 14, T0 fail 0, T1 0, mean T2 .9087, clean .214, T3 0, 638 vias, max 232 s
  (coldfire; video 229 s, T2 .595). vs FR: not comparable until pcb-7ze publishes the e2 FR smoke baseline.
- fr-keepout v13 (d273784) dev-v1 (champion): mean T2 .9865, clean .948, mean T3 .031, 327 vias. vs null:
  promote. vs FR: reject (no_regression on xy-limit; v15 fixes this).
- Freerouting 2.4.1 dev-v1: T0 fail 0, T1 0, mean T2 .9833, clean .897, mean T3 .629, 403 vias, max 212 s.
- null-router dev-v1 and smoke-v1: T0 ok, T1 0, T2 0, clean pass 0.
- Spread (pcb-6sh, e1): single-run T2 deltas under .01 are noise (.03 on coldfire/video when load-flagged).

## Risks
- Promotion is stuck until 1 more dev T0-T3 win stacks on v15 (k = 4 gives lo > 0) or the human accepts the RFC.
  Smoke-only gains (video, coldfire) do not count toward promotion.
- `-mt 4` (unverified): Freerouting threads may only speed up the optimizer phase, which never runs on video.
  Multi-threaded routing may also add clearance errors. The builder must compare unrouted counts and DRC to the
  1-thread run, not only the wall time.
- pi-interface: clear_starved still deletes routed copper near the other starved pads, so v15 stops at .6.
- dev-v1 sources are git-ignored data/boards/ files (ADR-0005). A builder write there makes dev fail closed.
  Guard: builder rule + verified referee restore copy (runs/referee/dev-v1-sources/, SHA256SUMS).
- The v13 gate is a one-type blacklist (starved_thermal). Gate changes need a unit test on the decision.
- Seeds are inert (pcb-4ba): the noise comes from the wall-clock cutoff. Time margin: smoke max 232 s of 300.
- One runner slot; a busy slot exits 75. Launch gpu-run bare. One scoring run per referee step.
- The lead is the costliest role. Keep reviews short. pcb-zwy scripts the compare.

## Next (PLAN c20261008-114158)
- The human accepted pcb-dsb with no pick; read as A then B (ADR-0006). A is an eval/ change, so it needs a
  new release; e2 rules stay in force until then.
- [referee] 1. pcb-7ze (P1): publish job fr-smoke-e2-20261008-101000 only; no relaunch. 2. pcb-alb (P1, blocked
  by 7ze): write rule A in compare.py decide() + PROTOCOL §6 + tests; informational recompare (v15 vs v13 should
  promote, other decisions unchanged); no VERSION/RELEASES/champions edits. pcb-zwy after.
- [builder] pcb-0s5 (P1, reopened, gate open): -mt 4 on video x2 + coldfire, unconnected/T1/T3 vs v13; ship v16.
- [lead] REVIEW: once pcb-alb lands, file the release RFC (name e3, approved tree = that commit, may stored e2
  rows be reused). Then plan the release bead (RELEASES line, v15 promote, smoke champion) and B data beads.
- [human] Confirm pcb-dsb covers B (dev-v2) too; release RFC for A follows this cycle.
