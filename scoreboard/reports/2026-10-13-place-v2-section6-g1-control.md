# place-v2 under e7, comparison release g1: section 6 for the control (grid packing against its own runs)

Task pcb-r7bm, 2026-10-13. Section 6 of eval/PROTOCOL.md read from stored rows by scoreboard/tools/decide_place_suite_g1.py: no run, no promote decision, no hidden-test call. Every number below the marker line is in the .json beside this file.

## Rules (written from the cfg alone and hashed, with the cfg and the tool, before any row was read)

- F1 THE COMPARISON is release g1's: the bytes of eval/compare.py at commit 4507179, read from git, their blob id checked against c6d013aa1b2e756aef860695929d7569eddcc813, loaded from a file by path under their own module name; the module's GATE must read "g1". A blob git does not give, another blob id or another GATE stops the tool. The words and every condition are decide()'s own.
- R1 SIDES: changed, because the place-v1 tool's text names place-v1's run ids and two fixed candidates, and the sides are arguments here. Champion B = grid packing: every row of the runs named in the bar file scoreboard/baselines/grid-e7-place-v2.json, as that many seeds a board; each rows file must be the bar file's by id and sha256. A = B: the champion's rows on both sides (the control, rule C1); no candidate row is read. Carried: decide() takes per-(board, seed) rows and averages a board's seeds before anything else; condition 4 reads 'clean on every seed' for B, and A's clean share below 1 as 'not clean'.
- R2 SECOND READING: changed, because a first-run reading of the control would not be A = B: none is computed.
- R3 ROLE: changed, because place-v2 exists now and is the suite that decides (the accepted request comms/rfc/2026-10-11-second-placement-suite.md part (iii), letter B: place-v2 decides promotion, place-v1 guards). The role is the cfg's: place-v2 is read with the role "dev", and this reading's word is decide() under that role. Beside it the report gives decide() under the other role, labelled as not the suite's word. Only a suite read with the role dev can read promote; a guard's best word is INCONCLUSIVE (carried).
- R4 P0 FIRST: carried. A void row (P0_ok false) must carry T0 false, T2 = 0, clean false and the flag P0, so that decide() reads it as a T0 failure with T2 0; a row that breaks this, or the flag P0 on a row whose P0 passed, stops the tool.
- R5 CONDITION 5 through the adapter: carried (place_suite's meta.json has none of decide()'s six names). evaluator = the rows' evaluator; suite and suite_sha256 = the meta key's suite and manifest_sha256; budget = the pin (name, commit, eval_commit, budget_s, seed) and placer_cap_s; kicad_version = the versions in the routed rows' detail; hardware = the number of pinned CPUs and the jobs of the run (the runner stores no machine name: a gap). Runs of one side that differ among themselves in these fields stop the tool; every row must say scorer p1 and carry the pin. Added, because the sides are arguments: the evaluator must be e7, the key's suite the cfg's suite, its manifest sha256 the suite file's and the bar file's, the pin's commit the cfg's pin.
- R6 REGRESSION LIST: carried in substance, changed in its words because the old text names place-v1. Neither placement suite has an earlier champion (grid packing is the first on both), so no regression list exists: decide() is called without one and condition 4 reads this suite only.
- R7 WHAT COUNTS: changed, because of release g1 and because place-v2's rows are runs of their own, not composed files. The comparison is F1's, so no file of eval/ in the tree the tool runs in enters the computation but the suite file eval/suites/place-v2.json, which must have the sha256 the bar file names: the place-v1 tool's tree guard and its three amendments have no object here. The champion's runs count by the bar file's rows sha256; no candidate run is read. This is a reading, not a promote decision: scoreboard/champions.json, scoreboard/evaluated.txt, the noise files, the bars and every published report of e7's readings are not written; no hidden-test call.
- C1 THE CONTROL (F6): decide() for the champion's runs against the same runs. It must show: conditions 2, 4 and 5 hold; condition 3 does not; every paired difference is 0 and no board is won or lost; the word is INCONCLUSIVE when condition 1 holds on the champion's own rows and REJECT with the reason 'failed 1_integrity_and_no_shorts' when it does not (a board that fails P0 counts as a T0 failure). Anything else: the control's report says so, the tool exits 3, and no candidate row is read. A candidate on a suite read with the role dev is read only when the cfg names a control of the same suite, bar file (by sha256) and tool (by sha256) that passed.
- C2 CONDITION 1 IS READ AS IT IS (F8): the report names every board behind a failed condition 1 with each row's run, P0, T0 and T1, and gives conditions 2 to 5 with their numbers all the same. No rule is bent: a reject is the reading.
- C3 g1's CONDITION 2: its clean half reads the interval over B's steady boards only. The report lists the boards left out (clean_left_out: clean in some of B's rows and not in others) and gives the interval over all boards beside it, labelled as not read by g1.

## What I knew of the rows when the rules were fixed

- The grid's three runs on place-v2 are published (the bar file, pcb-o1sv): mean T2 .598462, clean on 3, 2 and 2 of 35 boards, and 10 boards with no grid fit in each run. A board with no fit is a P0 failure and so a T0 failure, so I expect condition 1 to fail on the champion's own rows and the control's word to be REJECT through condition 1 alone (F6 as the lead corrected it).
- The clean counts differ between the grid's runs (3, 2, 2), so I expect at least one board in clean_left_out.
- While building the tool I printed, from the three grid runs of place-v2, the key names of each meta.json with its pin, placer cap, number of pinned CPUs, jobs and source, and the key names of the first row of grid-place-v2-e7-aa1 (no tier value).
- No candidate row was opened in this step. From earlier tasks I know the published results of placement-v4 and joint-search-v2 on place-v2 (pcb-jy5i, pcb-n4o3) and the lead's note that NavigationThing_NavigationThing reads T1 1 in each candidate run; none of it enters a control.
- Before this rules step the tool read grid rows of place-v1 once, in a dry control written under runs/referee/pcb-r7bm/dry/ (not published): to see that the bar and meta checks pass on place-v1's stored files before the tool's hash is recorded.

## The sides as the cfg names them

```json
{
 "bar": "scoreboard/baselines/grid-e7-place-v2.json",
 "champion": "grid packing",
 "date": "2026-10-13",
 "mode": "control",
 "pin": "f5d8428",
 "role": "dev",
 "rules_file": "scoreboard/reports/2026-10-13-place-v2-section6-g1-control.rules.json",
 "stem": "scoreboard/reports/2026-10-13-place-v2-section6-g1-control",
 "suite": "place-v2",
 "suite_sha256": "de7d9abe620190cd286b9f4b40f2ee9d20c14a67a01a0c83e31b07f0448eb75b",
 "task": "pcb-r7bm"
}
```

<!-- results below this line are written by the tool; the text above is hashed -->

## Result

**REJECT** (failed 1_integrity_and_no_shorts), place-v2 read with the role dev; this suite cannot read promote here. Under the role guard (not the suite's word): REJECT (failed 1_integrity_and_no_shorts). Comparison g1: eval/compare.py at 4507179, blob c6d013aa1b2e, GATE g1.

| 1 integrity, no shorts | 2 not worse | 3 improves | 4 no regression | 5 same conditions |
|---|---|---|---|---|
| FAILS | holds | FAILS | holds | holds |

- Sides: A = the champion's own rows (A = B), 35 boards, seeds a board [3]; B = grid packing, runs grid-place-v2-e7-aa1, grid-place-v2-e7-aa2b, grid-place-v2-e7-aa3b, seeds a board [3]. Mean T2 0.598462 against 0.598462, clean share 0.066667 against 0.066667, T0 failures on 10 against 10 boards.
- 1 (T0 true and T1 = 0 on every board of A): FAILS; boards behind it: 13.
  - DasBlinkinput_Das_Blinkinput: P0 fails in 3, T0 fails in 3, T1 above 0 in 0 of 3 rows (grid-place-v2-e7-aa1: T0 False, T1 None; grid-place-v2-e7-aa2b: T0 False, T1 None; grid-place-v2-e7-aa3b: T0 False, T1 None)
  - ESP07-Breakout_ESP07-Breakout: P0 fails in 3, T0 fails in 3, T1 above 0 in 0 of 3 rows (grid-place-v2-e7-aa1: T0 False, T1 None; grid-place-v2-e7-aa2b: T0 False, T1 None; grid-place-v2-e7-aa3b: T0 False, T1 None)
  - LED_port-status_LED_port-status: P0 fails in 3, T0 fails in 3, T1 above 0 in 0 of 3 rows (grid-place-v2-e7-aa1: T0 False, T1 None; grid-place-v2-e7-aa2b: T0 False, T1 None; grid-place-v2-e7-aa3b: T0 False, T1 None)
  - LiPoSensor_lipo_sensor: P0 fails in 3, T0 fails in 3, T1 above 0 in 0 of 3 rows (grid-place-v2-e7-aa1: T0 False, T1 None; grid-place-v2-e7-aa2b: T0 False, T1 None; grid-place-v2-e7-aa3b: T0 False, T1 None)
  - Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M: P0 fails in 3, T0 fails in 3, T1 above 0 in 0 of 3 rows (grid-place-v2-e7-aa1: T0 False, T1 None; grid-place-v2-e7-aa2b: T0 False, T1 None; grid-place-v2-e7-aa3b: T0 False, T1 None)
  - NRC2016_z80: P0 fails in 3, T0 fails in 3, T1 above 0 in 0 of 3 rows (grid-place-v2-e7-aa1: T0 False, T1 None; grid-place-v2-e7-aa2b: T0 False, T1 None; grid-place-v2-e7-aa3b: T0 False, T1 None)
  - NavigationThing_NavigationThing: P0 fails in 0, T0 fails in 0, T1 above 0 in 3 of 3 rows (grid-place-v2-e7-aa1: T0 True, T1 3; grid-place-v2-e7-aa2b: T0 True, T1 3; grid-place-v2-e7-aa3b: T0 True, T1 3)
  - VariableGainAmplifier_AnalogFrontEnd: P0 fails in 0, T0 fails in 0, T1 above 0 in 3 of 3 rows (grid-place-v2-e7-aa1: T0 True, T1 1; grid-place-v2-e7-aa2b: T0 True, T1 1; grid-place-v2-e7-aa3b: T0 True, T1 1)
  - WeatherSpot_Weather_station_unit: P0 fails in 3, T0 fails in 3, T1 above 0 in 0 of 3 rows (grid-place-v2-e7-aa1: T0 False, T1 None; grid-place-v2-e7-aa2b: T0 False, T1 None; grid-place-v2-e7-aa3b: T0 False, T1 None)
  - avr_frs_shield_avr_frs: P0 fails in 0, T0 fails in 0, T1 above 0 in 3 of 3 rows (grid-place-v2-e7-aa1: T0 True, T1 4; grid-place-v2-e7-aa2b: T0 True, T1 4; grid-place-v2-e7-aa3b: T0 True, T1 4)
  - clock_cb2: P0 fails in 3, T0 fails in 3, T1 above 0 in 0 of 3 rows (grid-place-v2-e7-aa1: T0 False, T1 None; grid-place-v2-e7-aa2b: T0 False, T1 None; grid-place-v2-e7-aa3b: T0 False, T1 None)
  - filament_extruder_extruder: P0 fails in 3, T0 fails in 3, T1 above 0 in 0 of 3 rows (grid-place-v2-e7-aa1: T0 False, T1 None; grid-place-v2-e7-aa2b: T0 False, T1 None; grid-place-v2-e7-aa3b: T0 False, T1 None)
  - phone_rtty_interface_phone_rtty_rev_b: P0 fails in 3, T0 fails in 3, T1 above 0 in 0 of 3 rows (grid-place-v2-e7-aa1: T0 False, T1 None; grid-place-v2-e7-aa2b: T0 False, T1 None; grid-place-v2-e7-aa3b: T0 False, T1 None)
- 2 (lower bounds at least -0.005): holds; T2 0.0; clean share over B's 34 steady boards 0.0 (over all boards, not read by g1: 0.0); clean_left_out (1): bypass_crossmix_bypass_crossmix.
- 3: FAILS; T2 +0.000000 [+0.000000, +0.000000] over 35 boards; clean share +0.000000 [+0.000000, +0.000000] over 35 boards; T3 +0.000000 [+0.000000, +0.000000] over 25 boards; wins 0, losses 0, ties 35 (by tier {}); loses none and wins one on T0..T3: False.
- 4: holds; the champion is clean on every seed on 2 boards (Prototyping_Workshop_Prototyping_PCB, kitspace_Potentiometer_mount_16LED); of them not clean for A: none.
- 5: holds; fields that differ: none (evaluator, suite, suite sha256, budget, hardware, KiCad version through the adapter).

## The control (rule C1)

PASSED: on A = B conditions 2, 4 and 5 must hold, condition 3 must not, every difference must be 0, and the word must be REJECT with the reason 'failed 1_integrity_and_no_shorts' (condition 1 fails on the champion's own rows: the boards above).

## Limits

- The rows are stored rows; nothing was routed or placed for this reading.
- Hardware in condition 5 is the pinned CPU count and the jobs only; load at run time is not compared.
- Seeds a board: A [3], B [3]; condition 4 holds A to 'clean in every row it has' on the champion's always-clean boards.
- decide() sees a P0 failure only as the void row's T0 failure (P0 is no column of its own).

Not written: scoreboard/champions.json, scoreboard/evaluated.txt, the noise files, the bars and every published report of e7's readings are not written; no hidden-test call.
