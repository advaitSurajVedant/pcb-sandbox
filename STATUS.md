# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345); no e5 rows yet. dev-v2 (56 real boards) promotes, dev-v1 guards.
Placement: placement@v2 is registered (pcb-6ba closed, commit e1bac4a; scoring task pcb-3se names the commit).
Builder, informational: the Referee's P0 check passes 35 of 35 placed boards and the builder's pad check finds 0
conflicts on 35 (v1: 132 on 11 boards, 39 of them shorts). The 6 boards that shorted under v1 route with v19
(6263c98, 300 s): T0 true, T1 0, T2 1.0 on 5 and .9375 on 1-Wire-Wing, T3 0, 0, 0, 11, 24, 30. The other 29
are not routed with v2 yet. Cause of v1's shorts, now confirmed on all 6 boards: a hole pad of a part on one side
lay on a pad of a part on the other side (the placer's occupancy was per side).
Gate 1 (legal output end to end): all 3 builder steps are spent, 0 counted; the verdict is the Referee's 2c run.
Scorer (pcb-n03 in progress; 2b done: grid packing, and pad_conflicts, t1_kinds, t3_kinds in the row; 2c = the
run: human, grid packing, placement-v2): draft (eval/e2e.py, place_suite.py, grid_pack.py). place-v1 data = 36
boards; pcb-bqd (drops 3 boards: 33 plus reserve) is the builder's next task; freeze pcb-6wn deferred.
A/A: job 1 exit 0 at 19:40, nothing published yet. Job e5-aa-j2-20261009-200350 running (heartbeat fresh at 21:00;
6 runs; v20 at f1ef758 on dev-v2 and dev-v1 last; exit expected about 23:35); then floors, v20's verdict, rule A
and the hidden test (0 of 4 monthly runs used). Champion: fr-keepout v16 (20c48ec).
Method lines (methods.md; no change at REVIEW c202419: nothing scored, no noise floor yet): fr-keepout active,
frozen after pcb-wfb and pcb-14j; placement exploring (gate 1: 0 of 3 counted, 3 pending); 3 lines queued.

## Results (referee)
Draft placement scorer, informational, in no release:
- Step 2b (referee handoff pcb-n03-2b; eval pytest 255 pass): placement-v1's IGN01A: P0 pass, pad_conflicts 13,
  T1 8, all pad to pad (none with a track, via or zone), T2 .875, T3 23. Grid packing on PWRmeter_PWMeter (13
  free parts): fits, P0 pass, pad_conflicts 0, T1 0, T2 1.0, T3 0.
- Step 2a: 2 human references with v19 (300 s): P0 pass, T0 true, T1 0, T2 1.0; T3 12, 17 (fixed-part courtyards).
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 human references, 59 pass and 80 fail; all
  36 place-v1 references pass. KiCad-clean 88: 59 pass, 29 fail (no board area 4, outside 7, pad box 18).
e3 (reference only since e4 was accepted; no e4 or e5 rows yet):
- fr-keepout v16 (20c48ec) smoke-v1, champion (scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v16-e3.md):
  n 14, T0 fail 0, T1 0, mean T2 .9095, clean 3/14, mean T3 0, 627 vias, max 249.8 s (video). Width scan 0/14.
- fr-keepout v19 (6263c98) dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): n 97, T0 fail 0,
  T1 0, mean T2 .9986, clean 96/97 (bms-c1 has 57 unconnected), mean T3 .010, 332 vias, max 262.8 s. vs v16:
  26 W / 54 T / 17 L, 0 T0-T3 losses. Real (7): v19 .9805, v16 .9233, Freerouting e2 .8995; synth (90) 1.000.
- fr-keepout v16 dev-v1, champion: mean T2 .9937, clean 94/97, mean T3 .010, 332 vias, max 273.0 s.

## Risks
- A P0 pass is not a legal placement: eval P0 passed placement-v1 boards with overlapping pads (6 of 35 shorted).
  T1 still fails them, so nothing illegal counts. Decided (ADR-0007 amendment 2): P0 stays as the Goal contract
  lists it; a pad rule in P0 is the human's option at the e6 release; the scorer reports pad_conflicts meanwhile.
- placement-v2 is unmeasured by the Referee, and 29 of its 35 boards were never routed (34 of the 35 placed files
  differ from v1's, so v1's routed numbers don't carry over). T3 on 3 routed boards (11, 24, 30) has no breakdown.
- Grid packing (the floor, and the place suite's first champion) may not fit some boards: its rows never go back,
  and the fit count is unknown until 2c. The rule stays strict until then; a looser one is the human's option.
- place-v1: 33 boards after pcb-bqd plus the reserve that qualifies (4 candidates, never routed; "about 40" asked).
  The clean ceiling is unmeasured: 1 kept board can never be clean, and 2c's human run counts all T3 kinds.
- The pad-box rule as written rejects 18 human references that KiCad passes; the release request must show that
  count and the cut-box option (ADR-0007 amendment 1). No reference exercises the keep-out rule.
- No e5 counting row yet (the referee's one job slot is the path to the freeze). torch missing. main-tree eval/
  differs from e5 (aa_runs, placement.py, e2e.py, grid_pack.py): countable runs only from release worktrees.
- dev-v1 is saturated (guard only); smoke can only reject; 31 of 56 dev-v2 boards can never be clean (input errors).
- Cost: referee steps run long (2b: 96 turns, $4.09; its handoff says 42). A 2nd gpu-run job per role exits 75.

## Next (after REVIEW c20261009-202419)
- [builder] pcb-bqd (data): drop usb_hub, Teensy_Uno, Biscay_Blueeye_sipm-fpga; 33 boards plus the reserve.
- When j2 exits (about 23:35): pcb-2mc steps 3-4 (floors, v16 rows), pcb-wfb step 2 (v20 verdict, hidden test),
  pcb-14j, then pcb-n03 2c as one job (human, grid, placement-v2 at e1bac4a): gate 1 verdict, clean ceiling.
- Lead: park fr-keepout (frozen) after pcb-wfb and pcb-14j, then pcb-6wn. [human] torch in pyproject.toml (pcb-h0g).
