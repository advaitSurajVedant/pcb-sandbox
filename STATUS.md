# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e3 in force (release ece601a, RELEASES line 8e8f3c6). e3 = e2
suites and metrics + rule A (dev promote = >=1 T2 win and 0 T0-T3 losses). e2 numbers are for reference only.
Champion: fr-keepout v16 (20c48ec). champions.json: dev-v1 = v16 e3 rows (runs/eval/fr-keepout@v16-e3/dev);
smoke-v1 still v13 e2 rows. Two open RFCs wait for the human (router pcbnew = pcb-7sc; evaluator track width).
Cycle 20261008-164214-c1: both beads closed in scope, no gpu job. Incidents unchanged (58). No ops report.
router/ unchanged. data/ unchanged (verified by diff).
- Builder pcb-ivc: harvest bug fixed. scripts/build_boardset.py pick_rules() = orig > upgraded > none,
  recorded as rules_source in rows and skipped records; tests/test_pick_rules.py passes. 3-board check
  (informational, registry/runs/2026-10-08-builder-pcb-ivc-01.json) T2 before -> after: PocketBeagle .186 ->
  1.0 (T3 14), hackrf .674 -> .976, OLIMEX .351 -> .934. None accepted yet (T3 > 0). Of the 7 accepted GitHub
  rows, 6 are orig; splitflap chainlinkBuddyTDisplay is none.
- Referee pcb-2rk: closed in about 25 turns (2 board runs). Report below. New referee bead pcb-a69 (P2,
  e4 material); the lead appended it to the track-width RFC as a bundle request.

## Results (referee)
e3 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md, *-v17-e3.md, *-v16-e3.md):
- fr-keepout v19 (6263c98) dev-v1: n 97, T0 fail 0, T1 0, mean T2 .9986, clean 96/97 (only bms-c1, 57
  unconnected as in v16), mean T3 .010, 332 vias, max 262.8 s (bms-c1). vs v16: 26 W / 54 T / 17 L, 0 T0-T3
  losses; T2 wins synth-L2-1 (.929 -> 1.0) and pi-interface (.6 -> 1.0); the rest are T5 runtime.
  Width scan: 0/97 boards with new copper < 0.1 mm (pi-interface min 0.2 mm = its Default netclass).
  Rule A: promote, HELD (pcb-7sc). vs v17: 1/89/7, all T5, aggregates equal: the width fix cost nothing.
- Real-reference audit (scoreboard/reports/2026-10-08-real-reference-audit.md, 8 GitHub boards): 1232 of 2424
  connections lost at harvest. Causes: .kicad_pro not carried 553 (fixed by pcb-ivc), whole-zone strip from
  starved_thermal / same-net zones_intersect 132, KiCad 9 minimums on KiCad 5 designs 38, Fomu joint 77, ulx3s
  0.19 mm clearance + cascade 394, real design errors 38. If (a)+(b) were fixed, 4 of 8 reach T2 1.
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
- dev-v1 is saturated (v19 clean 96/97; only bms-c1 left). dev-v2 (ADR-0006 B) depends on real boards. The
  34 rejected references were checked without their rules; the re-harvest has not run yet. Even after it,
  zone-strip and KiCad 9 minimum policies (audit recs 2-3) may keep good references out.
- e3 false positive pcb-a69 (blind/micro vias as *.Cu) can delete copper on HDI boards until e4.
- Cost (token_report, 1 day): lead 59.6 USD / 78 runs is the largest role; referee hit the turn cap 6 times.
  Audits stay scoped (30 turns, table first).
- bms-c1 uses 263-273 of 300 s. Under load it could hit the cutoff.
- router/ imports pcbnew (gridroute.py, 9.0.8-checked) without an ADR until pcb-7sc is decided. This also
  holds the v19 promote.
- One runner slot; busy slot exits 75. Seeds are inert; noise comes from the wall-clock cutoff.

## Next (PLAN c20261008-170630)
- [builder] pcb-gv2 P1: re-run the harvest check with pick_rules on the 34 rejected references.
  scripts/reharvest_rejected.py writes to runs/builder/reharvest/ (no data/ writes). It runs foreground
  batches, since gpu-run only starts router/ or eval/ scripts, and resumes across cycles. Audit rec 4
  (netless pads) is measured as netless_frac only; the lead decides that policy after the report.
- [referee] pcb-eci P1: score v16 on smoke-v1 under e3 (one job, in-step wait), then set smoke-v1 champion =
  v16 e3 rows. Report also has a per-board T2-loss table (headroom for the next completion bead).
- pcb-a69 deferred (e4 bundle) until the human answers the track-width RFC; the lead reopens it.
- [human] pcb-7sc (router pcbnew: A amend ADR-0002, lead recommends) and evaluator-track-width-check (option
  1 + pcb-a69 bundle = e4). On pcb-7sc A: ADR-0007, then the referee promotes v19 on dev-v1 (+ v19 smoke e3).
- Later: zone-strip / KiCad 9 minimum policy RFC if pcb-gv2 shows they block many references; dev-v2
  manifest + release RFC; bms-c1 batch GND island stitching (v20).
