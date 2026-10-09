# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 now covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 approved (eval/VERSION = e5, 9b047b0). pcb-60c closed: the human applied step 3 (716d345: fanout timeout
opt-in and off in both FR specs, PROTOCOL 1(d)/7, release note filed). Left: pcb-x8c verifies the final tree
(full eval tests, canaries, dev-v2 hash 2dd54ac0) and writes the e5 RELEASES line (release commit 716d345).
dev-v2 (56 real boards) promotes, dev-v1 guards. Accepted 10-09: RFCs pcb-z3t, pcb-ywy.
Placement data pcb-512: P0 check passes 56 of 140 references (overlap 76, outside area 18); routing not launched.
Champion: fr-keepout v16 (20c48ec). Candidate v20 (f1ef758, pcb-lhd closed: vias-only stitch batch) needs an
e5 score with rule A (pcb-wfb), then the hidden test (harness pcb-0te done, 0 of 4 monthly runs used).
Method lines (methods.md, REVIEW c112506, no change): fr-keepout active, no builder steps left; parked as the frozen inner
router after pcb-wfb and pcb-14j; placement exploring (gate 1: 0 of 3); joint-search, predictor, own-router queued;
ripup-search, search, controllers retired (folded into joint-search). No noise floor yet, so nothing plateaus.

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
- No counting row until pcb-x8c adds the e5 RELEASES line. The e5 tree (716d345) has not passed the full tests yet.
  Builder background runs die with the step: foreground or gpu-run. torch not in pyproject.toml (pcb-h0g waits).
- Quick runs (200 s) don't compare with dev scores (300 s). T3 counts input errors too (metrics.py reports
  input_errors but doesn't subtract them); a track under the board minimum counts twice in T3 (e4 limit).
- dev-v1 is saturated (v19 clean 96/97) and is only a guard under e5. Smoke (T2 .9095) can only reject.
  31 of 56 dev-v2 boards keep fixed input errors, so they can never be clean (T3 counts them): compare versions.
- e5 fixes the duplicate-uuid T0 hole (48/48 c6x cases) in kicad_py import-ses; fr-keepout output changes there.
- Cost (1 day, list price): $93; lead $38.9 (39 runs), referee $38.7. Referee e5 steps: 1a 90 turns, 1b 74,
  2 81 (cut off at the cap with no note or handoff). Give referee steps one deliverable each.
- The P0 overlap rule (76 of 140 fail) is not checked against KiCad DRC yet (pcb-512 step 3).
  Referee e5 steps capped twice on in-step investigation: pcb-x8c forbids jar reading and what-if runs.
- Zone fills: DRC runs on stored fills without a refill (A/A draft: bms-c1 +2.7% area). bms-c1 uses 263-273 of
  300 s. One runner slot; a busy slot exits 75. Seeds are inert.

## Next (PLAN c20261009-114909)
- [referee] pcb-x8c (P0, one step, 40 turns): preflight, full eval tests, canaries (20/0), suite hashes, then the
  e5 RELEASES line only. Then pcb-2mc: step 1 launches v16 A/A (3x dev-v2, 1x dev-v1) and unblocks pcb-n03; the
  referee works on pcb-n03 while that job runs; step 2 FR 2.4.1 job; steps 3-4 noise files, then publish.
  Then pcb-wfb (v20, rule A; hidden test "not worse" if promote) and pcb-14j (FR 2.5.0, no fanout timeout), then pcb-nig.
- [builder] pcb-512 step 3 (P0): parallel route_refs.py, KiCad DRC check of 3 overlap fails, route the P0-passing
  references in foreground batches of 8 (no gpu-run this step); step 4 picks ~40, writes the manifest and the
  referee freeze task, then [placement] pcb-g6o (placer v1, block of 2; gate 1 at 3 steps).
  Deferred: qnx, dp5, h9a, 73y, h0g.
- Lead: once pcb-wfb and pcb-14j publish, park fr-keepout as frozen (its version and FR version) and make
  placement active; joint-search becomes exploring then.
- [human] Add torch to pyproject.toml (run.sh; program.md approves it) so pcb-h0g can run.
