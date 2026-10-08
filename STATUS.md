# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e3 in force (release ece601a, RELEASES line 8e8f3c6). e3 = e2
suites and metrics + rule A (dev promote = >=1 T2 win and 0 T0-T3 losses). e2 numbers are for reference only.
Champion: fr-keepout v16 (20c48ec). champions.json: dev-v1 = v16 e3 rows (runs/eval/fr-keepout@v16-e3/dev);
smoke-v1 still v13 e2 rows. Two open RFCs wait for the human (router pcbnew; evaluator track width).
Cycle 20261008-144927-c1: pcb-p60 and pcb-zwy closed. Incidents unchanged (58). No new referee score.
- Builder pcb-p60: v19 (6263c98) gridroute width = net netclass track width (else Default), floor
  max(board min, 0.1 mm); vias likewise. Informational (300 s): width_scan on 5 boards lists none;
  pi-interface 4 -> 0 unconnected kept at real width, synth-L2-1 1 -> 0, shorts 0. bms-c1 back to 57
  unconnected: 0 of 8 pairs fit at 0.25-0.4 mm, so v18's 57 -> 54 relied on 0.2 mm tracks.
- Referee pcb-zwy (about 25 turns, under cap): scoreboard/tools/compare_reports.py = per-board compare,
  W/T/L, rule A and width scan of new copper in one command (playbook bullet 24). Checked against v11/v10 and
  v17/v16 (24/60/13, NARROW pi-interface). score_release now moves a taken run dir and checks --notes.
- registry/pending.txt stops at v15 (builder has not appended v16-v19); beads drive scoring meanwhile.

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
- Illegal copper scoring as routed: e3 has no width check. Until e4, only compare_reports --width (bullet
  23/24) guards promotes. v17 and v18 carry the bug; neither should become champion.
- dev-v1 is nearly saturated (clean 96/97; only bms-c1 left). More dev wins will be small or T5; dev-v2
  (ADR-0006 B) is needed for real signal.
- bms-c1 uses 265-273 of 300 s. Under load it could hit the cutoff.
- Referee hit the 60-turn cap in 5 scoring steps. pcb-zwy (one compare + width command) is the fix; pcb-rvb
  is its first test. Token report (1 day, list price): lead $58 of $130, referee $47; keep reviews short.
- router/ imports pcbnew (gridroute.py, now 9.0.8-checked) without an ADR until pcb-7sc is decided.
- One runner slot; busy slot exits 75. Seeds are inert; noise comes from the wall-clock cutoff.

## Next (PLAN c20261008-150622)
- [referee] pcb-rvb (P1, GATE OPEN: pcb-p60 closed, candidates json = v19 = 6263c98): score v19 on dev-v1
  e3 vs v16 with compare_reports --width. Promote stays HELD while pcb-7sc is open. pcb-2rk next cycle
  (it depends on pcb-rvb).
- [builder] pcb-7nx (P1): planted synth L3 level (2 layers, 16-30 nets), 20 boards + synth-v1-L3 manifest,
  L0-L2 byte-identical, difficulty probe with v19 at 120 s on 4 boards; also appends v19 to pending.txt.
  Gives dev-v2 (ADR-0006 B) a synthetic hard tier; real hard boards wait on the pcb-2rk audit.
- [human] pcb-7sc (router pcbnew: A amend ADR-0002, lead recommends) and evaluator-track-width-check (lead
  supports option 1, e4). If both are accepted: ADR-0007, then referee cuts e4 and rescores v16.
- Later: dev-v2 manifest + release RFC (after pcb-7nx and pcb-2rk), bms-c1 at real width, smoke rescore of
  the new champion, FR 2.4.1 dev under e3.
