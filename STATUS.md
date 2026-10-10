# STATUS (lead-owned, at most 60 lines)

## Now
Kit 7.1 (2026-10-08): the goal is end to end (schematic and starter board in, placed and routed board out);
M1 covers placement too: the place-v1 suite and the end-to-end scorer. Placement tier P0 comes before T0.
e5 released (RELEASES e5 = 716d345); no e5 rows yet. dev-v2 (56 real boards) promotes, dev-v1 guards.
Placement: placement@v1 is registered (pcb-g6o closed, commit bbc257e; scoring task pcb-3se deferred). Builder,
informational: the Referee's P0 check passes 35 of 35 placed boards; routed with v19 (6263c98, 300 s): T0 false
0, T1 > 0 on 6 boards, T2 = 1 on 21, mean T2 .979, T3 = 0 on 10, slowest 273 s.
Those T1 failures are not router shorts: all 39 are a through-hole pad on a surface pad of another part, before
any routing. Cause (read in the code, confirmed on IGN01A only): the placer's occupancy is per side, so through-hole
parts on B.Cu lie under surface parts on F.Cu. Fix = pcb-6ba (placement-v2), the last gate 1 step; v1 misses gate 1.
Scorer (pcb-n03 in progress; 2b grid packing plus pad_conflicts and T1/T3 kinds in the row, then 2c the run):
draft (eval/e2e.py, eval/place_suite.py). place-v1 data = 36 boards; pcb-bqd (drop usb_hub and 2 same-repository
boards: 33 plus reserve) deferred behind pcb-6ba; freeze pcb-6wn deferred. pcb-p73 closed: nothing dropped for T3.
A/A: job 1 exit 0 at 19:40, nothing published yet. Job e5-aa-j2-20261009-200350 running since 20:03 (6 runs; v20
at f1ef758 on dev-v2 and dev-v1 last; exit expected about 23:35); then floors, v20's verdict, rule A and the
hidden test (0 of 4 monthly runs used). Champion: fr-keepout v16 (20c48ec).
Method lines (methods.md; no change at PLAN c202419: nothing scored, no noise floor yet): fr-keepout active,
frozen after pcb-wfb and pcb-14j; placement exploring (gate 1: 0 of 3 counted, step 3 = pcb-6ba); 3 lines queued.

## Results (referee)
Draft placement scorer, informational, in no release:
- Step 2a (referee handoff pcb-n03-2a; eval pytest 246 pass): 2 human references end to end with the pinned v19
  (6263c98, 300 s): P0 pass, T0 true, T1 0, T2 1.0; T3 12 and 17, all courtyard overlaps between fixed parts.
- Step 1b (scoreboard/reports/2026-10-09-place-p0-calibration.md): 139 human references, 59 pass and 80 fail; all
  36 place-v1 references pass. KiCad-clean 88: 59 pass, 29 fail (no board area 4, outside 7, pad box 18).
e3 (reference only since e4 was accepted; no e4 or e5 rows yet):
- fr-keepout v16 (20c48ec) smoke-v1, champion (scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v16-e3.md):
  n 14, T0 fail 0, T1 0, mean T2 .9095, clean 3/14, mean T3 0, 627 vias, max 249.8 s (video). Width scan 0/14.
- fr-keepout v19 (6263c98) dev-v1 (scoreboard/reports/2026-10-08-dev-v1-fr-keepout-v19-e3.md): n 97, T0 fail 0,
  T1 0, mean T2 .9986, clean 96/97 (bms-c1 has 57 unconnected), mean T3 .010, 332 vias, max 262.8 s. vs v16:
  26 W / 54 T / 17 L, 0 T0-T3 losses. T2 wins: synth-L2-1 (.929 -> 1.0) and pi-interface (.6 -> 1.0).
  Real/synth split: real (7) v19 .9805, v16 .9233, Freerouting e2 .8995; synth (90) 1.000, .9992, .9898.
- fr-keepout v16 dev-v1, champion: mean T2 .9937, clean 94/97, mean T3 .010, 332 vias, max 273.0 s.

## Risks
- A P0 pass is not a legal placement yet: eval P0 passes boards whose pads overlap (6 of 35 for placement-v1).
  T1 still fails them, so nothing illegal counts. Decided (ADR-0007 amendment 2): P0 stays as the Goal contract
  lists it; a pad rule in P0 is the human's option at the e6 release; the scorer reports pad_conflicts meanwhile.
- place-v1: 33 boards after pcb-bqd plus the reserve that qualifies (4 candidates, never routed; "about 40" asked).
  The clean ceiling is unmeasured: 1 kept board can never be clean, and 2c's human run counts all T3 kinds.
- The pad-box rule as written rejects 18 human references that KiCad passes (3 by under 0.1 mm2); the scorer's
  release request must show that count and the cut-box option (ADR-0007 amendment 1: own-frame box as written,
  59 of 139 pass; cut to the board frame, 61). No reference exercises the keep-out rule.
- No e5 counting row yet (the referee's one job slot is the path to the freeze). torch missing. main-tree eval/
  differs from e5 (aa_runs, placement.py, e2e.py): countable runs only from release worktrees.
- Quick runs (200 s) don't compare with dev scores (300 s). T3 counts input errors, and a narrow track twice (e4).
- dev-v1 is saturated (v19 clean 96/97) and is only a guard under e5. Smoke (T2 .9095) can only reject.
  31 of 56 dev-v2 boards keep fixed input errors, so they can never be clean (T3 counts them): compare versions.
- Cost (1 day): $70 (referee 32.6, lead 27.6); referee steps run long (2a: 61 turns, its handoff says 40). DRC
  uses stored zone fills (no refill). bms-c1 uses 263-273 of 300 s. A 2nd gpu-run job per role exits 75.

## Next (PLAN c20261009-202419)
- [builder] pcb-6ba (P0; placement gate 1 step 3): placement-v2, a pad with a hole blocks both sides; eval P0 and
  the pad check on all 35 before any routing; routes the 6 boards (done when T1 = 0). Then pcb-bqd (deferred 1 h).
- [referee] pcb-n03 2b: grid packing; pad_conflicts, t1_kinds, t3_kinds in the row; 2 boards, no suite run.
- When j2 exits (about 23:35): pcb-2mc steps 3-4 (floors, v16 rows), pcb-wfb step 2 (v20 verdict, hidden test),
  pcb-14j, then pcb-n03 2c (human, grid, placement-v2: the gate 1 verdict and the clean ceiling).
- Lead: park fr-keepout (frozen) after pcb-wfb and pcb-14j, then pcb-6wn. [human] torch in pyproject.toml (pcb-h0g).
