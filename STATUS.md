# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 now covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345; pytest 191, canaries 20/20, hashes match); no e5 rows yet. dev-v2 (56 real
boards) promotes, dev-v1 guards. Accepted 10-09: RFCs pcb-z3t, pcb-ywy.
Placement data pcb-512 (in progress): P0 passes 56 of 140 references; job place512-20261009-115527 exited 0 (55
routed by v19; informational: T2 1 on 37, T1 0 on 53, all T0 false from layer names only). Slot free at PLAN c153218.
Builder c120425 only polled (4 turns): step 4 was not done (the respec was only in the bead notes; now on top).
Referee c120425 (pcb-2mc step 1): slot busy, so no launch. It wrote the A/A tooling eval/jobs/aa_runs.py and
cpu_wrap.py (test_aa_runs ok) and the specs runs/referee/e5-aa/ (job1 dry run clean; LAUNCH.md), then started pcb-n03
eval/placement.py. It hit the cap (81/80, $4.77) with no handoff; 2 of its placement tests fail (recovery note on pcb-n03).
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
- place-v1 T0: references lack KiCad 9 layer names (pcbnew save adds them): canonicalize, and check P0 overlap
  (76 of 140 fail) against KiCad DRC (pcb-512 step 4). Only 37 references route to T2 1: suite may be under 40.
- No e5 counting row yet (pcb-2mc first; its jobs hold the slot for hours). torch missing (pcb-h0g waits).
  main-tree eval/ differs from e5 (aa_runs, placement.py): countable runs only from release worktrees.
- Quick runs (200 s) don't compare with dev scores (300 s). T3 counts input errors too (metrics.py reports
  input_errors but doesn't subtract them); a track under the board minimum counts twice in T3 (e4 limit).
- dev-v1 is saturated (v19 clean 96/97) and is only a guard under e5. Smoke (T2 .9095) can only reject.
  31 of 56 dev-v2 boards keep fixed input errors, so they can never be clean (T3 counts them): compare versions.
- Cost (1 day): $93 (lead 38.9, referee 38.7). One deliverable per referee step (c120425 capped 81/80).
- DRC uses stored zone fills (no refill). bms-c1 uses 263-273 of 300 s. One slot; busy exits 75. Seeds inert.

## Next (PLAN c20261009-153218)
- [builder] pcb-512 step 4 (top of its description now): canonicalize the 140 inputs and references (kicad_py
  resave), T0 re-check of the 55 routed rows, KiCad DRC courtyards_overlap vs place_p0 (2x2). No gpu-run this step.
  Step 5: pick about 40 (P0 both, T0, T1 0, T2 1; at least 25), write data/boards/placement, manifest, SHA256SUMS,
  run card, referee freeze task. Then [placement] pcb-g6o (placer v1, block of 2; foreground batches only).
- [referee] pcb-2mc step 1, LAUNCH ONLY: bare --status, launch e5-aa-j1 (LAUNCH.md), dep remove pcb-n03, then
  bd defer pcb-2mc --until=+3h. Then pcb-n03 under its own claim, ONE deliverable (1a: the 2 failing tests),
  note + handoff by turn 40; no eval/jobs or router edits while j1 runs. Job 2 drops the second FR dev-v2 run.
  After pcb-2mc: pcb-wfb (v20, rule A; hidden test "not worse" if it promotes), pcb-14j (FR 2.5.0), pcb-nig.
- Lead: after pcb-wfb and pcb-14j publish, park fr-keepout (frozen), placement active, joint-search exploring.
- [human] RFC pcb-rjp (per-role gpu-run slot: the e5 jobs hold the only slot for hours); add torch to
  pyproject.toml (run.sh) so pcb-h0g can run.
