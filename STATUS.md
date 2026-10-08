# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e3 in force (release ece601a, RELEASES line 8e8f3c6). e3 = e2
suites and metrics + rule A (dev promote = >=1 T2 win and 0 T0-T3 losses). e2 numbers are for reference only.
Champion: fr-keepout v16 (20c48ec). champions.json: dev-v1 = v16 e3 rows (runs/eval/fr-keepout@v16-e3/dev);
smoke-v1 still v13 e2 rows. Two open RFCs wait for the human (router pcbnew = pcb-7sc; evaluator track width).
Cycle 20261008-155705-c1: pcb-6sx closed (no fix); pcb-2rk hit max turns; pcb-by5 closed by lead (no v20).
Incidents unchanged (58). No ops report this cycle. router/ unchanged (no new pcbnew imports).
- Builder pcb-6sx: hypothesis NOT met, no v20 (informational). bms-c1's 765 FR violations are static
  (overlapping In1/In2 planes in the DSN); the 57 unconnected are mostly GND zone islands (17 F.Cu pour
  islands). FR cap 150 s + 30 stitch tries: 58 unconnected, 288.7 s. Reverted. Idea: batch GND island
  stitching (one via per island, one refill + DRC per batch). New: scripts/six_board.py.
- Referee pcb-2rk: 61 turns (about 3 USD), only the report skeleton. Partial JSONs in runs/referee/
  ref-audit/. Lead reading (informational): manifest T2 matches the run WITHOUT .kicad_pro for PocketBeagle
  (.186), hackrf (.674), OLIMEX (.370 vs .351); WITH it + refill: 1.0 / .976 / .934. So the main loss looks
  like rules not carried at harvest. Reopened with a 30-turn scope (fill the table, 3 runs, file the bug).

## Results (referee)
e3 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md, *-v17-e3.md, *-v16-e3.md):
- fr-keepout v19 (6263c98) dev-v1: n 97, T0 fail 0, T1 0, mean T2 .9986, clean 96/97 (only bms-c1, 57
  unconnected as in v16), mean T3 .010, 332 vias, max 262.8 s (bms-c1). vs v16: 26 W / 54 T / 17 L, 0 T0-T3
  losses; T2 wins synth-L2-1 (.929 -> 1.0) and pi-interface (.6 -> 1.0); the rest are T5 runtime.
  Width scan: 0/97 boards with new copper < 0.1 mm (pi-interface min 0.2 mm = its Default netclass).
  Rule A: promote, HELD (pcb-7sc). vs v17: 1/89/7, all T5, aggregates equal: the width fix cost nothing.
- fr-keepout v17 (956f47f): same aggregates as v19, but its pi-interface win used 0 mm copper. Not eligible.
- fr-keepout v16 (20c48ec) dev-v1, champion: mean T2 .9937, clean 94/97, mean T3 .010, 332 vias, max 273.0 s.
e2 (reference only):
- v16 dev-v1 vs v13: promote, 4 W / 1 T / 92 L (losses mostly T5); T2 wins pi-interface, view_screen, bms-c1,
  xy-limit.
- Freerouting 2.4.1 dev-v1: mean T2 .9833, clean .897, mean T3 .629, 403 vias, max 212 s.
- Freerouting 2.4.1 smoke-v1: n 14, T1 2 (carte_test), mean T2 .7337, clean 3/14, mean T3 62.43.
- fr-keepout v13 smoke-v1 (smoke champion): n 14, T0 fail 0, T1 0, mean T2 .9087, clean .214, T3 0, max 232 s.
- null-router dev-v1 and smoke-v1: T2 0, clean 0. Spread (pcb-6sh): T2 deltas under .01 are noise.

## Risks
- e3 has no width check. Until e4, only compare_reports --width (bullet 23/24) guards promotes. v19 passes it.
- dev-v1 is saturated (v19 clean 96/97; only bms-c1 left). Planted L3 did not add difficulty, so dev-v2
  (ADR-0006 B) depends on real boards, which first need the pcb-2rk audit. If the harvest dropped project
  rules, the 34 rejected references (and maybe dev-v1's GitHub cases) were checked with KiCad defaults.
- Open-ended referee audits drift into what-if variants and hit the turn cap (pcb-2rk, about 3 USD).
- bms-c1 uses 263-273 of 300 s. Under load it could hit the cutoff.
- router/ imports pcbnew (gridroute.py, 9.0.8-checked) without an ADR until pcb-7sc is decided. This also
  holds the v19 promote.
- One runner slot; busy slot exits 75. Seeds are inert; noise comes from the wall-clock cutoff.

## Next (PLAN c20261008-164214)
- [builder] pcb-ivc (P1): harvest bug found by the lead. process() takes .kicad_pro only from next to the
  original (absent in KiCad 5 repos) and ignores the migrated runs/tmp/_upgraded/<bid>.kicad_pro. Fix: use
  orig, else upgraded, else none (rules_source field) + test + 3-board check (PocketBeagle, operacake, OLIMEX
  G1) in a scratch OUT. No gpu-run job, no data/ suite changes.
- [referee] pcb-2rk (P1): fill the audit table from the existing JSONs, at most 3 runs (Fomu pro/nopro,
  ulx3s nopro), append its numbers to pcb-ivc (no new bead), close. 30 turns.
- [human] pcb-7sc (router pcbnew: A amend ADR-0002, lead recommends) and evaluator-track-width-check (lead
  supports option 1, e4). On pcb-7sc A: ADR-0007, then the referee promotes v19 on dev-v1.
- Next PLAN: re-harvest the 34 rejected references with pcb-ivc's fix (gpu job, builder) -> dev-v2 input.
  Decide whether chainlinkBuddyTDisplay (accepted, no project file) needs a re-check.
- Later: dev-v2 manifest + release RFC, bms-c1 batch GND island stitching (v20), smoke rescore of the
  champion, FR 2.4.1 dev under e3, generator difficulty features (not density).
