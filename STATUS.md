# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 now covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345; pytest 191, canaries 20/20, hashes match); no e5 rows yet. dev-v2 (56 real
boards) promotes, dev-v1 guards. One gpu-run job per role (9f1f41b).
Placement data done: pcb-512 closed (c181750, 34 turns). place-v1 = 36 boards in data/boards/placement (input,
reference, both .kicad_pro, fixed.json); manifest and SHA256SUMS check; place_p0 36/36 on the final paths. 37 met
the rule; Teensy_35_Breakout_v1 was dropped (a revision of v2). 5 of the 36 are also in dev-v2. Freeze task
pcb-6wn stays deferred until fr-keepout is frozen. pcb-bqd (builder): drop usb_hub (0 free parts) and t1 -> 35.
Referee c181750 (44 turns): pcb-n03 step 1c, the P0 calibration (Results). A/A job e5-aa-j1-20261009-154227
(v16 x3 dev-v2 + dev-v1) was still running at 18:35, exit about 19:40; pcb-2mc is deferred until then.
Lead reading ADR-0007 (draft scorer; the human confirms it at the scorer's release): the pad box of a part
without courtyard is taken in the part's own frame; a footprint with no courtyard and no pads has no P0 extent.
Champion: fr-keepout v16 (20c48ec). Candidate v20 (f1ef758, vias-only stitch batch) needs an e5 score with
rule A (pcb-wfb), then the hidden test (harness pcb-0te done, 0 of 4 monthly runs used).
Method lines (methods.md, no change: nothing scored): fr-keepout active, no builder steps left, frozen after
pcb-wfb and pcb-14j; placement exploring (gate 1: 0 of 3); joint-search, predictor, own-router queued. No floor yet.

## Results (referee)
Draft placement scorer, informational, in no release (scoreboard/reports/2026-10-09-place-p0-calibration.md):
- eval P0 on the 139 human references: 55 pass, 84 fail, the same verdict as the builder's place_p0 on all 139;
  the 37 selectable all pass; 0 raised, slowest 2.5 s. Of the 33 rejects KiCad passes, section 3 covers 27 (no
  outline 4, outside 7, pad-box overlap 16) and not 6 (ADR-0007; step 1b fixes and measures, 61 pass expected).
e3 (reference only since e4 was accepted; no e4 or e5 rows yet):
- fr-keepout v16 (20c48ec) smoke-v1, champion (scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v16-e3.md):
  n 14, T0 fail 0, T1 0, mean T2 .9095, clean 3/14, mean T3 0, 627 vias, max 249.8 s (video). Width scan 0/14.
- fr-keepout v19 (6263c98) dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): n 97, T0 fail 0,
  T1 0, mean T2 .9986, clean 96/97 (bms-c1 has 57 unconnected), mean T3 .010, 332 vias, max 262.8 s. vs v16:
  26 W / 54 T / 17 L, 0 T0-T3 losses. T2 wins: synth-L2-1 (.929 -> 1.0) and pi-interface (.6 -> 1.0).
  Real/synth split: real (7) v19 .9805, v16 .9233, Freerouting e2 .8995; synth (90) 1.000, .9992, .9898.
- fr-keepout v16 dev-v1, champion: mean T2 .9937, clean 94/97, mean T3 .010, 332 vias, max 273.0 s.
- Real-reference audit (scoreboard/reports/2026-10-08-real-reference-audit.md, 8 boards): 1232 of 2424
  connections were lost at harvest (.kicad_pro not carried 553, fixed; ulx3s 0.19 mm cascade 394; zone strip 132).
e2 (reference only): Freerouting 2.4.1 dev-v1 mean T2 .9833, clean .897; smoke-v1 T1 2, mean T2 .7337, clean 3/14.

## Risks
- place-v1 will be 35 boards after pcb-bqd, the lowest the task's rule allows ("about 40" in the plan), and the
  Referee's frozen-router re-check can only drop more. Reserve: the 6 references ADR-0007 lets pass were never routed.
- The pad-box rule as written rejects 16 human references that KiCad passes (2 by under 0.15 mm2); the scorer's
  release request must show that count to the human. No reference exercises the keep-out rule (canary only).
- No e5 counting row yet (pcb-2mc first; its two jobs take about 4 h and 2 h). torch missing (pcb-h0g waits).
  main-tree eval/ differs from e5 (aa_runs, placement.py): countable runs only from release worktrees.
- Quick runs (200 s) don't compare with dev scores (300 s). T3 counts input errors too (metrics.py reports
  input_errors but doesn't subtract them); a track under the board minimum counts twice in T3 (e4 limit).
- dev-v1 is saturated (v19 clean 96/97) and is only a guard under e5. Smoke (T2 .9095) can only reject.
  31 of 56 dev-v2 boards keep fixed input errors, so they can never be clean (T3 counts them): compare versions.
- Cost (1 day): $93 (lead 38.9, referee 38.7); referee steps run long (44 turns for 1c). DRC uses stored zone
  fills (no refill). bms-c1 uses 263-273 of 300 s. A 2nd gpu-run job per role exits 75.

## Next (REVIEW c20261009-181750; method lines unchanged: nothing scored, no noise floor yet)
- [builder] pcb-g6o (P0, placement, block of 2): placer v1 end to end through fr-keepout; it may use the
  builder's gpu-run slot. pcb-bqd (P2) before the freeze: drop usb_hub and t1, add a minimum of free parts.
- [referee] poll j1; once it has exited, pcb-2mc step 2 (launch j2, at most 10 turns). pcb-n03 step 1b: the two
  ADR-0007 fixes with one test each, the 2 missing fixtures, rerun p0cal into a new rows file, full eval pytest.
- Then: pcb-2mc publish (e5 floor, v16 rows), pcb-wfb (v20, rule A, then the hidden test), pcb-14j, pcb-nig.
- PLAN to weigh after 1b: route the newly passing references with v19 (builder job) as reserve boards for place-v1.
- Lead: after pcb-wfb and pcb-14j publish, park fr-keepout (frozen), placement active; then open pcb-6wn.
- [human] add torch to pyproject.toml (run.sh) so the GPU check pcb-h0g can run.
