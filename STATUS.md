# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e3 accepted (fd7d52a, RFC evaluator-e3-rule-a option 1, no C):
e2 suites and metrics + rule A (dev promote = >=1 T2 win and 0 T0-T3 losses). Release commit ece601a (pcb-7dt);
the RELEASES e3 line and every e3 result are still pending (pcb-zxo). No e3 numbers exist yet; the e2 numbers
below are for reference and are never mixed with e3. smoke-v1/dev-v1 manifests unchanged, 300 s/board.
Champion: fr-keepout v16 (20c48ec) by lead decision; champions.json still names v13 until pcb-zxo sets dev
champion_run from v16's e3 rows (smoke champion_run in a later step).
Cycle 20261008-125810-c1: pcb-7dt and pcb-644 closed. Incidents unchanged (58). Ops (cycle 120745): PLAN hit
41/40 turns from investigating in PLAN; this PLAN took 17.
- Referee pcb-7dt (verify only, no job): eval pytest 160 pass, canaries 17/17 under e3 (0 false positives),
  smoke/dev manifest sha256 unchanged (cd725e12.., 47165fa1..), dev-v1 restore copy SHA256SUMS ok.
- Builder pcb-644, no fix, router still v16: synth-L2-1 is chaotic. v15 code (--no-stitch) now also leaves 1
  net unrouted (N4 U10-1->U7-2), the same over 3 reruns. v15's 1.0 came from DSN wire splitting/order, not from
  its idea. Retry-on-tie variants did not help. Builder's next ideas: a canonical DSN, or a targeted single-net
  fallback for nets still unrouted after reroute. Gap: no builder handoff or run card for this step.
- Playbook cut-evaluator-release promoted (used for e2 and e3); the preflight bullet now allows eval/VERSION.

## Results (referee, e2; scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v16.md, *-v15.md, *-v13.md)
- fr-keepout v16 (20c48ec) dev-v1: n 97, T0 fail 0, T1 0, mean T2 .9937, clean 94/97, mean T3 .010, 332 vias,
  max 273 s (bms-c1). vs v13: **promote** 4-92-1 (T2 4-0: pi-interface .6, view_screen 1.0, bms-c1 .863,
  xy-limit; runtime 0-92). vs FR: promote 32-65-0. GitHub n 7: T2 .9233, clean 5/7 (v13 .8235, FR .8995).
  Not clean: bms-c1 (.863, T3 1), pi-interface (.6), synth-L2-1 (.929 = v13; v15's 1.0 was order luck, pcb-644).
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
- Dev headroom with v16 as champion: bms-c1 (.863), pi-interface (.6), synth-L2-1 (.929). Smoke gains (video,
  coldfire) cannot promote. Rule A counts wins, not their size, and synth-L2-1 flips with DSN wire order: an
  unrelated code change can win or lose it by chance. A v17 that wins only there must show the cause (e.g. all
  leftover unrouted nets fixed by a fallback), not just the T2 number.
- Video: the FR routing pass is single-threaded and capped by job_timeout. More gains need a bigger time share
  (about +10 unrouted per 50 s) or region partitioning with parallel FR processes (a big build).
- pi-interface: clear_starved still deletes routed copper near the other starved pads, so v15 stops at .6.
- dev-v1 sources are git-ignored data/boards/ files (ADR-0005). A builder write there makes dev fail closed.
  Guard: builder rule + verified referee restore copy (runs/referee/dev-v1-sources/, SHA256SUMS).
- Seeds are inert (pcb-4ba): the noise comes from the wall-clock cutoff. Time margin: smoke max 232 s of 300.
- One runner slot; a busy slot exits 75. Launch gpu-run bare. One scoring run per referee step.

## Next (PLAN 20261008-131356-c1)
- [referee] P0 pcb-zxo (ready, unchanged): RELEASES e3 line (release ece601a, approved 10afaed), then v16
  (20c48ec) on dev-v1 under e3, set dev champion_run. One job, one publish.
- [builder] P1 pcb-bi3 (ready): v17 = single-net fallback for nets still unrouted after reroute (synth-L2-1 N4;
  check pi-interface), deadline check, no added bms-c1 time. GATE CLOSED: foreground verify only. Run card and
  handoff required even with no fix.
- Next PLAN: if v17 is verified, score it on dev under e3 vs v16 (needs pcb-zxo rows); else FR 2.4.1 dev
  rescore. Then FR smoke, v16 smoke + smoke champion_run, pcb-2rk, pcb-zwy (blocked behind pcb-zxo).
- Then: pi-interface .6 (clear_starved deletes copper near other starved pads).
