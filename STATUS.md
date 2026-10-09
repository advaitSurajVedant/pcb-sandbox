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
PLAN c20261008-192222: one e4 release tree is built in the order pcb-ni9 (metric) -> pcb-0te (harness) -> pcb-jga
(RELEASES line, then scores). Any eval/ edit after the RELEASES line makes later runs informational (publish.py).
pcb-2mc is now the e4 floor; e3 job j2 is dropped. Deferred: pcb-9fk, pcb-qnx (reopens if c6x shows plain FR
beating v19 on 3+ real boards).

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
- Cost: the referee hit the turn cap 9 times, mostly by waiting on jobs inside a step. The cap is now 80, and
  every referee spec says: one job per step, never wait inside a step.
- Zone fills: DRC runs on stored fills without a refill; the A/A draft found refill changes (bms-c1 +2.7% area).
- bms-c1 uses 263-273 of 300 s and could hit the cutoff under load.
- One runner slot; a busy slot exits 75. Seeds are inert.

## Next (PLAN c20261008-192222)
- [referee] pcb-ni9 P0, 1 step: e4 metric (eval_track_width, via span), 2 canaries + 1 unit test, informational
  rescores (v17 pi-interface -> T2 .6; v16 real rows unchanged). No RELEASES line, no job. Closes pcb-a69.
- [referee] then pcb-0te (harness, 2 steps, plumbing only), pcb-jga (RELEASES line, one e4 job for v16 dev+smoke
  and v19 dev, rule A, "promote pending hidden test"), pcb-2mc (e4 floor from the kept runs + 2 more v19 runs),
  then pcb-nig, pcb-14j, pcb-j7g.
- [builder] pcb-c6x P0, step 2 of 3: route 40-60 screened boards (tiers A-D, spread over authors) with plain
  Freerouting and v19 at 300 s, CPUs 8-15,24-31, no gpu-run. Then pcb-0m7 (quick suite).
- [fr-keepout] pcb-lhd (v20, bms-c1 zone stitching) after pcb-0m7; then pcb-dp5, pcb-h9a. Gain bar: real
  mean +max(floor, .005).
- [own-router] its first block of 2 builder steps comes after fr-keepout's first 2-6 method steps (Shares).
- Lead: write the e4 floor and v19's e4 best into the ledger once published; then the hidden-test task for v19.
- [human] Later: the dev-v2 release RFC (after c6x), which will be e5.
