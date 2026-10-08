# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e2 is in force (eval/VERSION e2, ADR-0005; release 69e40e9,
RELEASES line e31730f): e1 + dev-v1 (97 boards: 90 synth, 7 GitHub) + zone refill op. smoke-v1 frozen,
300 s/board, Freerouting 2.4.1 reference. e1 results are never compared with e2 results.
Champion dev-v1 and smoke-v1: fr-keepout@v13 (d273784) until the referee edits champions.json for v16 (see Next).
Rows come from champions.json champion_run (sha-checked).
Cycle 20261008-120745-c1: pcb-kpn and pcb-xu1 closed. 0 new incidents, no ops report. pcb-rxv still unanswered.
- Builder pcb-kpn shipped v16 = v15 + router/fr_keepout/stitch.py (one through via per same-net zone-fill
  overlap, kept only if shorts/unconnected/errors improve; `--no-stitch` = v15). Its informational numbers
  (view_screen 1.0, bms-c1 .863 at 273 s) match the referee job.
- Referee pcb-xu1 (job v16-dev-e2-20261008-123502, e2 tree e31730f, gate 17/17): v16 **promotes** over v13 on dev.
- Lead decision: accept the §6 promote. The bms-c1 win (+.0072 at 273/300 s) is noise-sized. If it ties, the e2
  rule gives inconclusive, but rule A (pending e3) still promotes with 3 T2 wins and 0 T0-T3 losses, so the
  promote holds under both rules. Added that note to the RFC: with e3, the rescore is FR + v16 (4 jobs).

## Results (referee, e2; scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v16.md, *-v15.md, *-v13.md)
- fr-keepout v16 (20c48ec) dev-v1: n 97, T0 fail 0, T1 0, mean T2 .9937, clean 94/97, mean T3 .010, 332 vias,
  max 273 s (bms-c1). vs v13: **promote** 4-92-1 (T2 4-0: pi-interface .6, view_screen 1.0, bms-c1 .863,
  xy-limit; runtime 0-92). vs FR: promote 32-65-0. GitHub n 7: T2 .9233, clean 5/7 (v13 .8235, FR .8995).
  Not clean: bms-c1 (.863, T3 1), pi-interface (.6), synth-L2-1 (.929 = v13; v15 had 1.0, pcb-644).
  Informational v16 vs v15: reject (synth-L2-1).
- fr-keepout v15 (3b77536) dev-v1: mean T2 .9937, clean 94/97, T3 .010. vs v13 inconclusive 3-58-36 (e2 rule).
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
- bms-c1 uses 273 of its 300 s under v16 (stitch pass). Under load it could hit the cutoff. Optional passes
  need a deadline check (pcb-kpn lesson). The next candidate must not add time on bms-c1.
- Dev headroom with v16 as champion: bms-c1 (.863), pi-interface (.6), synth-L2-1 (.929). Under the e2 rule a
  new candidate needs 4 wins and there are only 3 boards left, so further dev promotes need e3 (pcb-rxv) or
  dev-v2 (ADR-0006 B). Smoke gains (video, coldfire) cannot promote.
- Video: the FR routing pass is single-threaded and capped by job_timeout. More gains need a bigger time share
  (about +10 unrouted per 50 s) or region partitioning with parallel FR processes (a big build).
- pi-interface: clear_starved still deletes routed copper near the other starved pads, so v15 stops at .6.
- dev-v1 sources are git-ignored data/boards/ files (ADR-0005). A builder write there makes dev fail closed.
  Guard: builder rule + verified referee restore copy (runs/referee/dev-v1-sources/, SHA256SUMS).
- Seeds are inert (pcb-4ba): the noise comes from the wall-clock cutoff. Time margin: smoke max 232 s of 300.
- One runner slot; a busy slot exits 75. Launch gpu-run bare. One scoring run per referee step.

## Next (PLAN 20261008-125810-c1)
- Human accepted e3 (fd7d52a: eval/VERSION = e3, option 1, C not included). e2 champion edits are dropped:
  v16 is champion by lead decision, and its e3 rows will set champion_run.
- [referee] P0 pcb-7dt: cut release e3 from 10afaed (score-neutral, verify only, no job).
- [referee] P0 pcb-zxo (after 7dt): RELEASES e3 line, then v16 (20c48ec) on dev-v1 under e3, set dev champion_run.
- Later PLANs (one job per referee step): FR 2.4.1 dev, FR smoke, v16 smoke + smoke champion_run. Then pcb-2rk,
  pcb-zwy (both blocked behind pcb-zxo so the claim picks the release first).
- [builder] P1 pcb-644: restore synth-L2-1 1.0 as v17 without adding bms-c1 time. Gate closed (no gpu-run).
  Under e3, that one win with 0 losses promotes.
- Candidate builder work after that: pi-interface .6 (clear_starved deletes copper near other starved pads).
