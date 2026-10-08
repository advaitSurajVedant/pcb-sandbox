# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e3 in force (release ece601a, RELEASES line 8e8f3c6). e3 = e2
suites and metrics + rule A (dev promote = >=1 T2 win and 0 T0-T3 losses). e2 numbers are for reference only.
Champion: fr-keepout v16 (20c48ec). champions.json: dev-v1 = v16 e3 rows (runs/eval/fr-keepout@v16-e3/dev);
smoke-v1 still v13 e2 rows. Two open RFCs wait for the human (router pcbnew = pcb-7sc; evaluator track width).
Cycle 20261008-150622-c1: pcb-rvb and pcb-7nx closed. Incidents unchanged (58). No ops report this cycle.
- Referee pcb-rvb: v19 scored (below). Rule A computes promote; HELD until pcb-7sc is decided. First run
  of compare_reports --width: about 30 turns, under the cap (pcb-zwy fix works).
- Builder pcb-7nx: synth L3 level (2 layers, 16-29 nets, 52-111 pads), 20 boards + data/manifests/
  synth-v1-L3.json, L0-L2 byte-identical (check_synth_det 110, bad=[]). Hypothesis NOT met (informational,
  v19 at 120 s): all probed boards clean in 6.7-7.8 s, also at a denser size (only 13/20 seeds plant there).
  Planted density does not make boards hard. pending.txt now has v19.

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
  (ADR-0006 B) depends on real boards, which first need the pcb-2rk audit (why routed GitHub references
  score T2 .04-.98).
- bms-c1 uses 263-273 of 300 s. Under load it could hit the cutoff.
- router/ imports pcbnew (gridroute.py, 9.0.8-checked) without an ADR until pcb-7sc is decided. This also
  holds the v19 promote.
- One runner slot; busy slot exits 75. Seeds are inert; noise comes from the wall-clock cutoff.

## Next (PLAN c20261008-155705)
- [builder] pcb-6sx (P1): bms-c1 at netclass width, fr-keepout v20. The loss is in the router (FR ends at
  job_timeout 203 s with 41 unrouted and 765 FR violations; the evaluator deleted only 5 items). Step 1
  diagnoses the violations and unrouted pairs from v19 artifacts, then ONE mechanism. Done: < 57
  unconnected, <= 280 s, the other 6 GitHub boards and synth-L2-1 not worse; no-fix close is allowed.
- [referee] pcb-2rk (P1) first: audit the 8 GitHub references (T2 loss per DRC type). It decides which real
  boards can enter dev-v2. Then pcb-by5 (gated on pcb-2rk + pcb-6sx): score v20 vs v16 (and vs v19),
  with the width scan. Promote stays HELD until pcb-7sc.
- [human] pcb-7sc (router pcbnew: A amend ADR-0002, lead recommends) and evaluator-track-width-check (lead
  supports option 1, e4). On pcb-7sc A: ADR-0007, then the referee promotes the best of v19/v20 on dev-v1.
- Later: dev-v2 manifest + release RFC (after pcb-2rk), smoke rescore of the new champion (gpu job, not in
  a cycle with pcb-2rk board runs), FR 2.4.1 dev under e3, generator difficulty features (not density).
