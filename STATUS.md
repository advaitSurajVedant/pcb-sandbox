# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. The human accepted all 3 RFCs on 2026-10-08. (1) Evaluator e4 (1d48870) = e3
plus eval_track_width (new copper narrower than max(board min, 0.1 mm) is T3 and pruned) plus the via layer span
(pcb-a69). It is not built or released yet, and e3 numbers are now reference only. (2) Router pcbnew is allowed in
a subprocess with the 9.0.8 check (ADR-0002); gridroute.py complies. (3) Referee MAX_TURNS is 80.
Champion: fr-keepout v16 (20c48ec). Before v19 can be promoted it needs an e4 dev score with rule A, then the
hidden test "not worse".
Method lines (methods.md): fr-keepout active (counts 0, W 11, best = its next e4-scored version), own-router
exploring, the rest queued. No noise floor yet, so no line can plateau.
REVIEW c20261008-192222: pcb-ni9 is done (e4 code: eval_track_width + via span, canaries 19/19, 167 tests; v17
pi-interface T2 1.0 -> .6 and v16's real rows unchanged, informational). There is no e4 RELEASES line yet: pcb-0te
(harness) comes next, then pcb-jga. pcb-c6x step 2 is done (48 real boards, informational), and step 3 is next.
Deferred: pcb-9fk. pcb-qnx's trigger is met (plain FR beats v19 on 3 T0-valid c6x boards), and PLAN decides it.

## Results (referee)
e3 (reference only since e4 was accepted; no e4 rows yet):
- fr-keepout v16 (20c48ec) smoke-v1, champion (scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v16-e3.md):
  n 14, T0 fail 0, T1 0, mean T2 .9095, clean 3/14, mean T3 0, 627 vias, max 249.8 s (video). Width scan 0/14.
  On 10 of 13 boards, unconnected_legal > fr_final.unrouted: connections are lost after Freerouting.
- fr-keepout v19 (6263c98) dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): n 97, T0 fail 0,
  T1 0, mean T2 .9986, clean 96/97 (bms-c1 has 57 unconnected), mean T3 .010, 332 vias, max 262.8 s. vs v16:
  26 W / 54 T / 17 L, 0 T0-T3 losses. T2 wins: synth-L2-1 (.929 -> 1.0) and pi-interface (.6 -> 1.0).
  Width scan 0/97. Rule A said promote (e3); pcb-jga redecides it under e4. v17 relied on 0 mm copper.
  Real/synth split: real (7) v19 .9805, v16 .9233, Freerouting e2 .8995; synth (90) 1.000, .9992, .9898.
- fr-keepout v16 dev-v1, champion: mean T2 .9937, clean 94/97, mean T3 .010, 332 vias, max 273.0 s.
- Real-reference audit (scoreboard/reports/2026-10-08-real-reference-audit.md, 8 boards): 1232 of 2424
  connections were lost at harvest. Causes: .kicad_pro not carried 553 (fixed, pcb-ivc), zone strip 132,
  KiCad 9 minimums 38, Fomu joint 77, ulx3s 0.19 mm cascade 394, real design errors 38.
e2 (reference only): Freerouting 2.4.1 dev-v1: mean T2 .9833, clean .897, mean T3 .629. On smoke-v1: T1 2,
  mean T2 .7337, clean 3/14, mean T3 62.43. null-router: T2 0.

## Risks
- Until the e4 RELEASES line exists (pcb-jga step 1), every new score is informational. An eval/ edit after it
  needs a new release (e5), so pcb-14j's adapter options must go in with pcb-0te.
- The e4 tree will include the hidden-test harness. It is score-neutral but not in the accepted RFC text. The
  human can object at the release report.
- dev-v1 is saturated (v19 clean 96/97), so it has no headroom. dev-v2 depends on real boards (c6x). T3 counts
  input errors too (metrics.py reports input_errors but doesn't subtract them). Policy RFC after c6x.
- Smoke has headroom (T2 .9095) but can only reject. Promotes need a dev T2 win, and only bms-c1 is left.
- c6x: both routers fail T0 on 18/48 real boards; 14 have duplicate all-zero footprint uuids (KiCad 4). Rejecting
  them biases dev-v2 against old boards; an integrity-key fix needs an RFC (e5, with dev-v2). 4 are unexplained.
- e4 known limit: a track under the board minimum counts twice in T3 (KiCad track_width + eval_track_width).
- Cost (1 day, list price): $147 total; lead $65, referee $58. The referee hit the cap 8 times, the lead 3 times.
- Zone fills: DRC runs on stored fills without a refill; the A/A draft found refill changes (bms-c1 +2.7% area).
- bms-c1 uses 263-273 of 300 s and could hit the cutoff under load.
- One runner slot; a busy slot exits 75. Seeds are inert.

## Next (REVIEW c20261008-192222; PLAN c20261008-192222)
- [referee] pcb-0te P1 (harness, 2 steps, plumbing only), then pcb-jga (RELEASES line, one e4 job for v16
  dev+smoke and v19 dev, rule A, "promote pending hidden test"), pcb-2mc (e4 floor from the kept runs + 2 more
  v19 runs), then pcb-nig, pcb-14j, pcb-j7g.
- [builder] pcb-c6x step 3: screen the 383 boards for >1 zero uuid, explain the 4 other T0 fails, reach 50+
  T0-passing boards (~10 easy guards), resave twice, dev-v2 manifest, then a referee freeze task. Then pcb-0m7.
- [fr-keepout] PLAN orders pcb-qnx (portfolio; c6x: v19 loses PSLab .749 vs .882, fails on 4_digit) and pcb-lhd
  (v20, bms-c1 stitching); then pcb-dp5, pcb-h9a. Gain bar: real mean +max(floor, .005).
- [own-router] its first block of 2 builder steps comes after fr-keepout's first 2-6 method steps (Shares).
- Lead: write the e4 floor and v19's e4 best into the ledger once published; then the hidden-test task for v19.
- [human] Later: the dev-v2 release RFC (after c6x), which will be e5.
