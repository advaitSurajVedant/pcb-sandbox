# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 now covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (pcb-x8c closed): eval/RELEASES e5 = release commit 716d345, approved 9b047b0. Final tree: pytest
191 passed, canaries 20/20 with 0 false positives, suite hashes match. e5 rows now count; none scored yet.
dev-v2 (56 real boards) promotes, dev-v1 guards. Accepted 10-09: RFCs pcb-z3t, pcb-ywy.
Placement data pcb-512 (in progress): P0 passes 56 of 140 references; job place512-20261009-115527 routes them with
v19 (14 of 56 at 12:02; holds the only slot, RFC pcb-rjp asks for one per role). All routed rows fail T0 (Risks).
Champion: fr-keepout v16 (20c48ec). Candidate v20 (f1ef758, pcb-lhd closed: vias-only stitch batch) needs an
e5 score with rule A (pcb-wfb), then the hidden test (harness pcb-0te done, 0 of 4 monthly runs used).
Method lines (methods.md, PLAN c120425, no change): fr-keepout active, no builder steps left, frozen after pcb-wfb
and pcb-14j; placement exploring (gate 1: 0 of 3); joint-search, predictor, own-router queued; ripup-search,
search, controllers retired. No noise floor yet, so nothing plateaus.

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
- place-v1 T0: the extracted references lack KiCad 9 user layer names ((9 "F.Adhes" user)); the router's pcbnew
  save adds them, so all 14 routed rows fail T0 (layers section only, 5-8 diffs). Canonicalize the inputs before the
  freeze, or every placer output fails T0 too (pcb-512 step 4). Informational, lead check runs/lead/t0_check.py.
  The P0 overlap rule (76 of 140 fail) is still unchecked against KiCad DRC (step 4 does it).
- No e5 counting row yet (pcb-2mc first). Background runs die with the step. torch missing (pcb-h0g waits).
- Quick runs (200 s) don't compare with dev scores (300 s). T3 counts input errors too (metrics.py reports
  input_errors but doesn't subtract them); a track under the board minimum counts twice in T3 (e4 limit).
- dev-v1 is saturated (v19 clean 96/97) and is only a guard under e5. Smoke (T2 .9095) can only reject.
  31 of 56 dev-v2 boards keep fixed input errors, so they can never be clean (T3 counts them): compare versions.
- e5 fixes the duplicate-uuid T0 hole (48/48 c6x cases) in kicad_py import-ses; fr-keepout output changes there.
- Cost (1 day): $93 (lead 38.9, referee 38.7). One deliverable per referee step (e5 steps took 74-90 turns).
- Zone fills: DRC runs on stored fills without a refill (A/A draft: bms-c1 +2.7% area). bms-c1 uses 263-273 of
  300 s. One runner slot; a busy slot exits 75. Seeds are inert.

## Next (PLAN c20261009-120425)
- [builder] pcb-512 step 4 (no gpu-run, no new routing): write inputs and references through pcbnew (kicad_py
  resave), re-check T0 of the routed rows against the canonical references, KiCad DRC courtyards_overlap on all 140
  references (selection = place_p0 AND KiCad pass). Step 5 (after place512 exits): pick ~40, manifest, SHA256SUMS,
  referee freeze task. Then [placement] pcb-g6o (placer v1, block of 2; gate 1 at 3 steps).
- [referee] pcb-2mc step 1: bare gpu-run --status first. Free: launch v16 A/A (3x dev-v2, 1x dev-v1) and drop the
  pcb-n03 dep. Busy: write the job specs under runs/referee/e5-aa/, then do pcb-n03 step 1 (placement.py P0 +
  10 canaries) under the pcb-2mc claim. Steps 2-4: FR 2.4.1 job, noise files, publish.
  Then pcb-wfb (v20, rule A; hidden test "not worse" if it promotes), pcb-14j (FR 2.5.0), pcb-nig.
- Lead: once pcb-wfb and pcb-14j publish, park fr-keepout as frozen (its version and FR version) and make
  placement active; joint-search then becomes exploring. Deferred: qnx, dp5, h9a, 73y, h0g.
- [human] RFC pcb-rjp (per-role gpu-run slot); add torch to pyproject.toml (run.sh) so pcb-h0g can run.
