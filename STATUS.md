# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 now covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345; pytest 191, canaries 20/20, hashes match); no e5 rows yet. dev-v2 (56 real
boards) promotes, dev-v1 guards. Accepted 10-09: RFCs pcb-z3t, pcb-ywy, pcb-rjp (gpu-run: one slot per role, 9f1f41b).
Placement data pcb-512 step 4 done (c153218, 31 turns): 140 inputs/references canonicalized (originals kept);
T0 canonical vs routed 55/55 true (informational). place_p0 vs KiCad free-part courtyards: pass+clean 56, pass+overlap
0, fail+overlap 51, fail+clean 33 (place_p0 stricter). Selectable (P0, T0, T1 0, T2 1): 37, so no rescue routing.
Referee c153218 (42 turns): launched e5-aa-j1-20261009-154227 (v16 x3 dev-v2 + dev-v1, release 55827e7;
at PLAN 18:17 runs 1-2 of 4 done, 0 censored, exit about 19:40); pcb-2mc deferred. pcb-n03 1a: both failures were test bugs; test_placement 20 passed.
Champion: fr-keepout v16 (20c48ec). Candidate v20 (f1ef758, pcb-lhd closed: vias-only stitch batch) needs an
e5 score with rule A (pcb-wfb), then the hidden test (harness pcb-0te done, 0 of 4 monthly runs used).
Method lines (methods.md, no change since c114909: nothing scored): fr-keepout active, no builder steps left,
frozen after pcb-wfb and pcb-14j; placement exploring (gate 1: 0 of 3); joint-search, predictor, own-router queued;
3 retired. No noise floor yet, so nothing plateaus.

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
- place-v1: 37 selectable (target ~40). The builder's place_p0 rejects 33 references KiCad passes; eval/placement.py
  P0 must be calibrated on those before the freeze (note on pcb-n03), or the suite scores legal placements as P0 fail.
- No e5 counting row yet (pcb-2mc first; its two jobs take about 4 h and 2 h). torch missing (pcb-h0g waits).
  main-tree eval/ differs from e5 (aa_runs, placement.py): countable runs only from release worktrees.
- Quick runs (200 s) don't compare with dev scores (300 s). T3 counts input errors too (metrics.py reports
  input_errors but doesn't subtract them); a track under the board minimum counts twice in T3 (e4 limit).
- dev-v1 is saturated (v19 clean 96/97) and is only a guard under e5. Smoke (T2 .9095) can only reject.
  31 of 56 dev-v2 boards keep fixed input errors, so they can never be clean (T3 counts them): compare versions.
- Cost (1 day): $93 (lead 38.9, referee 38.7). One deliverable per referee step (c120425 capped 81/80).
- DRC uses stored zone fills (no refill). bms-c1 uses 263-273 of 300 s. One gpu-run job per role; a 2nd exits 75. Seeds inert.

## Next (PLAN c20261009-181750; method lines unchanged: nothing scored, no noise floor yet)
- [builder] pcb-512 step 5, final (P0, data, no line): the 37 selectable boards into data/boards/placement (with
  .kicad_pro), data/manifests/place-v1.json + SHA256SUMS, checks on the final paths, run card, deferred referee
  freeze task; no routing. Next cycle: [placement] pcb-g6o, block of 2 (P0; may use the builder's gpu-run slot).
- [referee] pcb-n03 step 1c (one deliverable): eval/placement.py P0 on all 140 canonical references, report
  scoreboard/reports/2026-10-09-place-p0-calibration.md (must pass the 37; explain rejects KiCad passes). Under
  taskset 8-15,24-31 while the A/A job runs. If j1 has exited: first pcb-2mc step 2 (launch j2, at most 10 turns).
- Then: pcb-n03 1b (fixes + 2 fixtures), pcb-2mc publish (e5 floor, v16 rows), pcb-wfb (v20, rule A; hidden test
  "not worse" if it promotes), pcb-14j (FR 2.5.0), pcb-nig.
- Lead: after pcb-wfb and pcb-14j publish, park fr-keepout (frozen), placement active, joint-search exploring;
  then open the place-v1 freeze task.
- [human] add torch to pyproject.toml (run.sh) so the GPU check pcb-h0g can run.
