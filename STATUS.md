# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345); no e5 rows yet. dev-v2 (56 real boards) promotes, dev-v1 guards.
Placement: placement@v2 is registered (pcb-6ba closed, commit e1bac4a). Builder, informational: the Referee's P0
check passes 35 of 35 placed boards and the builder's pad check finds 0 conflicts on 35 (v1: 132 on 11 boards,
39 of them shorts). The 6 boards that shorted under v1 route with v19 (6263c98, 300 s): T0 true, T1 0, T2 1.0 on
5 and .9375 on 1-Wire-Wing, T3 0, 0, 0, 11, 24, 30; the other 29 are not routed with v2 yet. Cause of v1's
shorts (all 6 boards): a hole pad of a part on one side lay on a pad of a part on the other side.
Gate 1 (legal output end to end): all 3 builder steps are spent, 0 counted; the verdict is the Referee's step
2c-1 (ordered at PLAN c212929: placement-v2 in foreground batches this cycle, since job j2 holds the job slot).
Scorer (pcb-n03 in progress; 2b done: grid packing; pad_conflicts, t1_kinds, t3_kinds in the row; 2c-2 = the
reference and grid runs): draft, in no release. place-v1 data = 36 boards; pcb-bqd (3 boards out: 33 plus
reserve) is the builder's task this cycle; freeze pcb-6wn deferred.
A/A: job 1 exit 0 at 19:40, nothing published yet. Job e5-aa-j2-20261009-200350 running (heartbeat fresh at 21:30;
6 runs; v20 at f1ef758 on dev-v2 and dev-v1 last; exit expected about 23:35); then floors, v20's verdict, rule A
and the hidden test (0 of 4 monthly runs used). Champion: fr-keepout v16 (20c48ec).
Method lines (methods.md; no change at PLAN c212929: nothing scored, no noise floor yet): fr-keepout active,
frozen after pcb-wfb and pcb-14j; placement exploring (gate 1: 0 of 3 counted, 3 pending); 3 lines queued.

## Results (referee)
Draft placement scorer, informational, in no release:
- Step 2b (referee handoff pcb-n03-2b; eval pytest 255 pass): placement-v1's IGN01A: P0 pass, pad_conflicts 13,
  T1 8, all pad to pad, T2 .875, T3 23. Grid packing on PWRmeter_PWMeter: fits, P0 pass, T1 0, T2 1.0, T3 0.
- Step 2a: 2 human references with v19 (300 s): P0 pass, T0 true, T1 0, T2 1.0; T3 12, 17 (fixed-part courtyards).
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 references, 59 pass; all 36 place-v1 pass.
e3 (reference only since e4 was accepted; no e4 or e5 rows yet):
- fr-keepout v16 (20c48ec), champion: smoke-v1 (scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v16-e3.md) n 14,
  T0 fail 0, T1 0, mean T2 .9095, clean 3/14; dev-v1 mean T2 .9937, clean 94/97, mean T3 .010, max 273.0 s.
- fr-keepout v19 (6263c98) dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): n 97, T0 fail 0,
  T1 0, mean T2 .9986, clean 96/97 (bms-c1 has 57 unconnected), max 262.8 s; vs v16 26 W / 54 T / 17 L, 0 T0-T3
  losses. Real (7): v19 .9805, v16 .9233, Freerouting e2 .8995; synth (90) 1.000.

## Risks
- A P0 pass is not a legal placement: eval P0 passed placement-v1 boards with overlapping pads (6 of 35 shorted;
  T1 fails them). ADR-0007 amendment 2: P0 stays as the contract lists it; a pad rule is the human's option at e6.
- placement-v2 is unmeasured by the Referee until 2c-1, and 29 of its 35 boards were never routed (34 of the 35
  placed files differ from v1's, so v1's routed numbers don't carry over). T3 on 3 routed boards has no breakdown.
- Grid packing (the floor, and the place suite's first champion) may not fit some boards: its rows never go back,
  and the fit count is unknown until 2c-1. The rule stays strict until then; a looser one is the human's option.
- place-v1: 33 boards after pcb-bqd plus the reserve that qualifies (4 candidates, never routed; "about 40" asked).
  The clean ceiling is unmeasured: 1 kept board can never be clean, and 2c-2's reference run counts all T3 kinds.
- 2c-1 and 2c-2 run in the foreground (--jobs 4, builder CPUs), not as pinned jobs: enough for gate 1 legality only.
- The pad-box rule as written rejects 18 human references that KiCad passes; the release request must show that
  count and the cut-box option (ADR-0007 amendment 1). No reference exercises the keep-out rule.
- No e5 counting row yet (the referee's one job slot is the path to the freeze; a 2nd job exits 75). torch missing.
  main-tree eval/ differs from e5: countable runs only from release worktrees. Referee steps run long (2b: $4.09).
- dev-v1 is saturated (guard only); smoke can only reject; 31 of 56 dev-v2 boards can never be clean (input errors).

## Next (after PLAN c20261009-212929)
- [builder] pcb-bqd (data, P0): usb_hub, Teensy_Uno, Biscay_Blueeye_sipm-fpga out (folders moved, not deleted);
  33 boards plus the reserve that qualifies; placement@v2 P0 and pad check on added boards; no routing, no job.
- [referee] pcb-n03 step 2c-1, no job: placement-v2 (e1bac4a) on the manifest's boards, foreground batches on
  CPUs 8-15,24-31; report = gate 1 verdict, t1_kinds, t3_kinds, grid fit count (packer alone); closes pcb-3se.
- When j2 exits (about 23:35): pcb-2mc step 3 (floors, v16 rows), pcb-wfb step 2 (v20 verdict, hidden test),
  pcb-14j (they get the job slot); pcb-n03 2c-2 (reference and grid, routed: clean ceiling) in the foreground.
- Next PLAN: the builder's placement block from 2c-1's report (pass: toward gates 2 and 3; miss: small changes).
  Lead: park fr-keepout (frozen) after pcb-wfb and pcb-14j, then pcb-6wn. [human] torch (pcb-h0g waits).
