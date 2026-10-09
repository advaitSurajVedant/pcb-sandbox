# STATUS (lead-owned, at most 60 lines)

## Now
Milestone M1: trustworthy evaluation. Evaluator e3 in force (release ece601a, RELEASES line 8e8f3c6). e3 = e2
suites and metrics + rule A (dev promote = >=1 T2 win and 0 T0-T3 losses). e2 numbers are for reference only.
Champion: fr-keepout v16 (20c48ec), with e3 rows on both suites (runs/eval/fr-keepout@v16-e3/{dev,smoke}).
Three open RFCs wait for the human (router pcbnew = pcb-7sc; evaluator track width; referee MAX_TURNS = pcb-6dm).
Method lines (comms/plans/methods.md): fr-keepout active (best v19 e3 dev-v1, counts 0, W 11), own-router
exploring, ripup-search, search, controllers queued. No noise floor yet, so no line can plateau.
Cycle 20261008-182106 (REVIEW): no version was scored and no line moved. Only measurement work ran.
- Builder pcb-c6x step 1 (informational): input DRC screen of all 948 pcbench boards, 0 screen failures. 461 have
  0 copper input errors (383 with >=2 nets, from 304 repos). Rows: runs/builder/c6x/screen.jsonl.
- Referee pcb-2mc: A/A job 1 of 2 finished (exit 0), then the step hit the turn cap (61/60) before checkpointing.
  The lead added resume notes to the bead. Draft (unpublished): v16 matched its stored T2 on all 97 boards in both runs.
- Deferred: pcb-9fk (pcbench index), pcb-qnx (portfolio; reopens if the c6x sample shows plain Freerouting
  beating v19 on 3+ real boards).

## Results (referee)
e3:
- fr-keepout v16 (20c48ec) smoke-v1, champion (scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v16-e3.md):
  n 14, T0 fail 0, T1 0, mean T2 .9095, clean 3/14, mean T3 0, 627 vias, max 249.8 s (video). Width scan 0/14.
  On 10 of 13 boards, unconnected_legal > fr_final.unrouted: connections are lost after Freerouting.
- fr-keepout v19 (6263c98) dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): n 97, T0 fail 0,
  T1 0, mean T2 .9986, clean 96/97 (bms-c1 has 57 unconnected), mean T3 .010, 332 vias, max 262.8 s. vs v16:
  26 W / 54 T / 17 L, 0 T0-T3 losses. T2 wins: synth-L2-1 (.929 -> 1.0) and pi-interface (.6 -> 1.0).
  Width scan 0/97. Rule A says promote; the promote is HELD for pcb-7sc. v17 had the same aggregates but used 0 mm copper.
  Real/synth split: real (7) v19 .9805, v16 .9233, Freerouting e2 .8995; synth (90) 1.000, .9992, .9898.
- fr-keepout v16 dev-v1, champion: mean T2 .9937, clean 94/97, mean T3 .010, 332 vias, max 273.0 s.
- Real-reference audit (scoreboard/reports/2026-10-08-real-reference-audit.md, 8 boards): 1232 of 2424
  connections were lost at harvest. Causes: .kicad_pro not carried 553 (fixed, pcb-ivc), zone strip 132,
  KiCad 9 minimums 38, Fomu joint 77, ulx3s 0.19 mm cascade 394, real design errors 38.
e2 (reference only): Freerouting 2.4.1 dev-v1: mean T2 .9833, clean .897, mean T3 .629. On smoke-v1: T1 2,
  mean T2 .7337, clean 3/14, mean T3 62.43. null-router: T2 0.

## Risks
- e3 has no width check. Until e4, only compare_reports --width guards promotes.
- dev-v1 is saturated (v19 clean 96/97), so it has no headroom. dev-v2 depends on real boards (c6x). T3 counts
  input errors too (metrics.py reports input_errors but doesn't subtract them). Policy RFC after c6x.
- Smoke has headroom (T2 .9095) but can only reject. Promotes need a dev T2 win, and only bms-c1 is left.
- e3 false positive pcb-a69 (blind/micro vias as *.Cu) can delete copper on HDI boards until e4.
- Cost: the referee has hit the turn cap 9 times (latest: pcb-2mc 61/60, with no checkpoint). Its analysis
  scripts (hygiene, refill, finalize) eat turns. pcb-6dm (MAX_TURNS 80) and pcb-j7g are the remedies.
- Zone fills: the evaluator runs DRC on stored fills, with no refill. The A/A draft lists boards (bms-c1 +2.7% area)
  whose fills change on refill. Wait for the published report.
- bms-c1 uses 263-273 of 300 s and could hit the cutoff under load.
- router/ imports pcbnew (gridroute.py, 9.0.8-checked) without an ADR until pcb-7sc is decided; this also holds v19.
- One runner slot; a busy slot exits 75. Seeds are inert.

## Next (REVIEW c20261008-182106)
- [referee] pcb-2mc P0, step 2: launch job j2 first (spec runs/referee/aa/aa-e3-dev-j2.json, seeds 3-5), then
  finalize and publish scoreboard/noise/e3-dev-v1.json + report; checkpoint by turn 40. Then, chained: pcb-nig,
  pcb-0te (hidden-test harness), pcb-14j (Freerouting 2.5.0), pcb-j7g.
- [builder] pcb-c6x P0, step 2 of 3: route 40-60 screened boards (tiers A-D, spread over authors) with plain
  Freerouting and v19 at 300 s, CPUs 8-15,24-31, no gpu-run. Then pcb-0m7 (quick suite).
- [fr-keepout] pcb-lhd (v20, bms-c1 zone stitching) after pcb-0m7; then pcb-dp5, pcb-h9a. Gain bar: real
  mean +.005 (if the floor is .005), so bms-c1 needs at most 42 unconnected.
- [own-router] its first block of 2 builder steps comes after fr-keepout's first 2-6 method steps (Shares).
- Lead PLAN: set the noise floor in the ledger once published; file scoring beads as pending.txt grows.
- [human] pcb-7sc (A: ADR-0007, then promote v19), the track-width RFC (e4 with pcb-a69), pcb-6dm (referee
  MAX_TURNS 80). Later: dev-v2 release RFC.
