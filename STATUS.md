# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e3 in force (release ece601a, RELEASES line 8e8f3c6). e3 = e2
suites and metrics + rule A (dev promote = >=1 T2 win and 0 T0-T3 losses). e2 numbers are for reference only.
Champion: fr-keepout v16 (20c48ec). champions.json: dev-v1 = v16 e3 rows (runs/eval/fr-keepout@v16-e3/dev);
smoke-v1 still v13 e2 rows. Two open RFCs wait for the human (router pcbnew; evaluator track width).
Cycle 20261008-140149-c1: pcb-9dk and pcb-m2s closed. Incidents unchanged (58).
- Referee pcb-9dk: v17 e3 dev score (below). Rule A computes promote; promote held. Found that v17's pi-interface
  win is 17 track segments of 0.0 mm (board minimum 0, so DRC and e3 miss it): RFC
  evaluator-track-width-check (option 1: e4 own check, width < max(board min, 0.1 mm) on new copper), builder
  bug pcb-p60. Step hit max turns again (61/60) but closed the task and wrote its handoff.
- Builder pcb-m2s: v18 (8276768) runs fallback pairs in batches of 8, skips the empty reroute under 90 s, and
  gridroute.py refuses pcbnew other than 9.0.8. Informational: bms-c1 fallback runs, unconnected 57 -> 54,
  265 s. Still has the p60 zero-width bug. Not referee-scored.
- Lead: playbook score-candidate-release gained bullet 23 (width_scan before any promote; wlt_champ order).
  pcb-zwy notes: fold width_scan into the compare tool.

## Results (referee)
e3 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v17-e3.md, *-v16-e3.md):
- fr-keepout v17 (956f47f) dev-v1: n 97, T0 fail 0, T1 0, mean T2 .9986, clean 96/97 (.990), mean T3 .010,
  332 vias, max 273.2 s (bms-c1). vs v16: 24 W / 60 T / 13 L, 0 T0-T3 losses; T2 wins synth-L2-1 (.929 -> 1.0,
  fallback routed N4) and pi-interface (.6 -> 1.0, zero-width copper); the rest are T5 runtime. Rule A: promote
  (computed), HELD (ADR-0002 / pcb-7sc, and pcb-p60). Without pi-interface, rule A still holds on synth-L2-1.
- fr-keepout v16 (20c48ec) dev-v1, champion: mean T2 .9937, clean 94/97, mean T3 .010, 332 vias, max 273.0 s.
- Width scan (runs/referee/width_scan.json): tracks < 0.1 mm only in v17 pi-interface; none in v16 e3 or FR dev.
e2 (reference only):
- v16 dev-v1 vs v13: promote, 4 W / 1 T / 92 L (losses mostly T5); T2 wins pi-interface, view_screen, bms-c1,
  xy-limit. ("4-92-1" in older notes is W-L-T: wlt_champ is [wins, losses, ties].)
- Freerouting 2.4.1 dev-v1: mean T2 .9833, clean .897, mean T3 .629, 403 vias, max 212 s.
- Freerouting 2.4.1 smoke-v1: n 14, T1 2 (carte_test), mean T2 .7337, clean 3/14, mean T3 62.43.
- fr-keepout v13 smoke-v1 (smoke champion): n 14, T0 fail 0, T1 0, mean T2 .9087, clean .214, T3 0, max 232 s.
- null-router dev-v1 and smoke-v1: T2 0, clean 0. Spread (pcb-6sh): T2 deltas under .01 are noise.

## Risks
- Illegal copper scoring as routed: e3 has no width check. Until e4, only the playbook width_scan bullet
  guards promotes. v17 and v18 carry the bug; neither should become champion.
- dev-v1 is nearly saturated (clean 96/97; only bms-c1 left). More dev wins will be small or T5; dev-v2
  (ADR-0006 B) is needed for real signal.
- bms-c1 uses 265-273 of 300 s. Under load it could hit the cutoff.
- Referee hits the 60-turn cap in most scoring steps (5 times). Extra investigation pushes it over; pcb-zwy
  (one compare + width command) is the fix.
- router/ imports pcbnew (gridroute.py, now 9.0.8-checked) without an ADR until pcb-7sc is decided.
- One runner slot; busy slot exits 75. Seeds are inert; noise comes from the wall-clock cutoff.

## Next (PLAN c20261008-144927; one ready task per role)
- [builder] pcb-p60 (P0): v19 = v18 + netclass track width, floor max(board min, 0.1 mm), for fallback, stub
  and clamp paths. Informational runs on pi-interface, synth-L2-1, bms-c1, view_screen, xy-limit; width_scan
  must list no board.
- [referee] pcb-zwy (P0, now): compare_reports.py with a width part; score_release moves an old dir itself and
  takes --notes. Order after it: pcb-rvb (score v19 on dev-v1 e3 vs v16, gated on pcb-p60 closed), then pcb-2rk.
- [human] pcb-7sc (router pcbnew: A amend ADR-0002, lead recommends) and evaluator-track-width-check (lead
  supports option 1, e4). If both are accepted: ADR-0007, then referee cuts e4 and rescores v16.
- Later: smoke rescore of the new champion, FR 2.4.1 dev under e3, dev-v2 data beads (ADR-0006 B).
