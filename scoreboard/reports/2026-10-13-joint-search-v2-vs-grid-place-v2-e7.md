# joint-search-v2 against the grid on place-v2 under e7: line_gain from stored rows

## RULES (written and hashed before the tool read any joint-search-v2 row)

Task pcb-n4o3, line joint-search. Tool: scoreboard/tools/gain_place_suite_e7.py (its sha256, this head's and the cfg file's are recorded in
scoreboard/reports/2026-10-13-joint-search-v2-vs-grid-place-v2-e7.rules.json; the run step stops unless all three are the recorded ones). The definitions are those of
placement-v4's place-v2 verdict (scoreboard/tools/gain_place_v2_e7.py; gain_place_p1.gain(), t2(), clean() and
fails() are loaded unchanged), with the sides as arguments and the guard read by the lead's guard ruling of REVIEW c20261012-110532.

What I knew of the candidate's results when this section was fixed:
- Run 1 of joint-search-v2 on place-v2 (published run scalars): P0 35 of 35, mean T2 .928563, clean 15 of 35; the search returned placement-v4's own placement (state 0) on 25 boards.
- Run 2 (published run scalars): P0 35 of 35, mean T2 .929269, clean 15 of 35; state 0 returned on 24 boards.
- Run 3 (published run scalars): P0 35 of 35, mean T2 .928213, clean 16 of 35; state 0 returned on 25 boards.
- From those three scalars the 3-run mean T2 of the search is about .928682: about +.330220 above the grid bar's .598462 and about +.010690 above placement-v4's published 3-run mean .917992. So before the rules were fixed I knew that the mean rises far above the grid bar and by about twice the floor .005 above placement-v4.
- The grid bar on place-v2 (published): mean T2 .598462, clean 3, 2 and 2 of 35 in its three runs, 10 boards the grid does not fit; floor .005 (SE .001753), 12 of 35 boards noisy.
- placement-v4 on place-v2 (published; I wrote its verdict and saw its per-board rows): P0 35 of 35 in each of 3 runs, 3-run mean T2 .917992, clean in 3 of 3 runs on 14 of 35, line_gain yes against the grid bar by rules 1, 2 and 3; in this tool's null test it reads as losing its own 2 clean-flip boards against itself.
- STATUS.md's sentence that run 1 alone reads .928563 against placement-v4's .917992 (+.010571).
- The informational measure pcb-e4if: the search's returned boards routed for 540 s instead of 300 s on the 6 time-bound place-v2 boards read +.001633 mean T2.
- On place-v1 (published): joint-search-v2 mean T2 .997957, clean 22 of 34, line_gain yes against the grid bar; the hidden test answered yes to better on 18 boards.
- Not seen: no per-board score row of the search's three runs on place-v2 (no rows.jsonl of them, no rows key of their run reports, nothing under runs/board-levels/). Per board I saw only which state the search returned, the sha256 of its placed and scored boards (the run checks) and the wave minutes.

Inputs:
- suite: eval/suites/place-v2.json; floor: scoreboard/noise/e7-place-v2.json (groups.real.noise_floor = floors.champion_grid, the suite's published floor); bar file: scoreboard/baselines/grid-e7-place-v2.json;
- candidate: joint-search-v2 (joint-search@v2, source placer at 4caa5f9); its runs: joint-search-v2-place-v2-e7-r1, joint-search-v2-place-v2-e7-r2, joint-search-v2-place-v2-e7-r3; run reports: scoreboard/reports/2026-10-12-joint-search-v2-place-v2-e7-run1.json, scoreboard/reports/2026-10-13-joint-search-v2-place-v2-e7-run2.json, scoreboard/reports/2026-10-13-joint-search-v2-place-v2-e7-run3.json;
- side: the bar file's boards (T2 as published, clean by run), the bar's runs for the guard, and the noise file's boards.<id>.T2_spread and marked_for_load.

Stop conditions (checked before any comparison; a stop writes no report and prints no number):
- this head, the cfg file or the tool is not the one whose sha256 was recorded;
- the suite file is not the one the bar file and the noise file name (sha256), or they name another release,
  evaluator (e7) or scorer (p1); the floor differs between the bar file and the noise file;
- a side without exactly 3 runs or a candidate without exactly 3 runs (no reading from fewer);
- a rows file that is missing, holds a board twice, lacks a board of the suite (the board is named) or holds
  another; a row or run key whose scorer is not p1, evaluator not e7 or inner router not f5d8428;
- a run that is not its version's (run key: source and commit); a run report that does not say 'complete
  run for the verdict' with 0 failed checks, whose P0 count, mean T2 or clean count is not the rows', or whose
  published lines differ from the rows (P0, T0, T1, T2, T3, clean per board);
- a wave marked LOADED, or one that counts neither by the release tree nor by the suite's tree rule;
- candidate.placed_ref: a board whose placed board (sha256) differs between the two named runs;
- a bar rows file whose sha256 is not the published one; a bar value that is not the mean of the bar's
  stored rows; the bar's P0 differing between its runs.

Values:
- Every board of the suite counts (all real boards). A row that fails P0 has T2 = 0. Per board the candidate's
  T2 is the mean of its 3 stored runs. Clean on a side = clean in 3 of 3 runs.
- The side's T2 per board is the bar file's, its spread the noise file's. The candidate's own floor is
  reported beside the suite's with the rules whose yes or no differs under the larger; the word is formed
  with the suite's floor. The noise file and the bar file are not written.

Gain rules (program.md; gain_place_p1.gain()):
- rule 1: the candidate's mean T2 minus the side's is at least the margin = the larger of the floor and
  min(.01, a quarter of what the side's mean leaves to 1.0); a rise equal to the margin holds (1e-9);
- rule 2: at least 2 boards clean in 3 of 3 candidate runs and clean in no run of the side, and no board
  clean in any run of the side that is not clean in 3 of 3 candidate runs;
- rule 3: at least one board up by .10 or more (mean T2) and no board down by more than the larger of .03 and
  3 times its spread on the side.

Guard (the lead's guard ruling of REVIEW c20261012-110532):
- a P0 failure on any joint-search-v2 row (3 runs x the suite's boards) = no; the board and the failed check are
  named;
- a T0 or T1 failure on a joint-search-v2 row is NEW unless the grid fails the same tier on that board in every one of its
  3 runs. A new failure in any run = no. A failure that is not new does not decide; it is reported with
  both sides' shorts by run. The word under the place-v1 tool's guard (any T0 or T1 row) is reported beside.

The word (line_gain):
- no when the guard fails; else 'not decided' when a board falls beyond its rule-3 bound (the lead orders the
  re-run); else yes when at least one gain rule holds; else no.

<!-- results below this line are written by the tool; the text above is hashed -->

## Result

line_gain: {"verdict": "yes", "rule": "rule 1 and rule 2 and rule 3 (rule 1: mean T2 +0.330220 against 0.010000; rule 2: 12 boards newly clean, 0 lost; rule 3: 18 boards up by .10 or more, 0 beyond the fall bound)", "vs": "grid packing + the pin (bar scoreboard/baselines/grid-e7-place-v2.json, p1 beside e7, place-v2)"}

- candidate joint-search-v2: mean T2 0.928682 (by run [0.928563, 0.929269, 0.928213]), P0 pass by run [35, 35, 35], clean by run [15, 15, 16], clean in 3 of 3 on 15 boards;
- side: mean T2 0.598462; floor 0.005 (the candidate's own 0.00502, ratio 1.004; rules that differ under the largest: none);
- rule 1 holds: rise +0.330220 against the margin 0.010000;
- rule 2 holds: newly clean ['DasBlinkinput_Das_Blinkinput', 'ESP07-Breakout_ESP07-Breakout', 'NRC2016_z80', 'NiMH-Charger_NiMH_Charger', 'PCB_small_halogen_replacement', 'Photodiode_dethead', 'S4A-Mini-board_s4a-mini-board', 'avr_frs_shield_avr_frs', 'filament_extruder_extruder', 'iCE40-IO_ICE40-IO_Rev_A', 'phone_rtty_interface_phone_rtty_rev_b', 'wavegen_wavegen-alt']; lost none;
- rule 3 holds: 18 boards up by .10 or more; beyond the fall bound: none;
- guard holds over 105 rows: P0 failures 0, new T0 0, new T1 0, failures that are not new 3; the word under the place-v1 tool's guard: no;
- boards up, down, same: [29, 2, 4]; noisy boards of the candidate: 10 (largest spread 0.029608).

- guard row: {"run": 1, "board": "NavigationThing_NavigationThing", "tier": "T1", "candidate_T1": 1, "bar_fails_by_run": [true, true, true], "bar_T1_by_run": [3, 3, 3]}
- guard row: {"run": 2, "board": "NavigationThing_NavigationThing", "tier": "T1", "candidate_T1": 1, "bar_fails_by_run": [true, true, true], "bar_T1_by_run": [3, 3, 3]}
- guard row: {"run": 3, "board": "NavigationThing_NavigationThing", "tier": "T1", "candidate_T1": 1, "bar_fails_by_run": [true, true, true], "bar_T1_by_run": [3, 3, 3]}
- FOR THE LEAD: the two readings of the guard give different words. Under the place-v1 tool's guard (any T0 or T1 failure on a joint-search-v2 row) the word is NO (guard: a P0, T0 or T1 failure on a candidate row); under the lead's guard ruling of REVIEW c20261012-110532, which forms this report's word, it is YES.

Trees by run: run 1: 88cd7b9, c3d929c, counts by the tree rule (place_v2_tree_rule.py); run 2: 04a6bcd, b2a65e5, counts by the tree rule (place_v2_tree_rule.py); run 3: 71f01c1, 8c9e532, counts by the tree rule (place_v2_tree_rule.py). The placed boards of the 3 runs are equal on 30 of 35 boards (sha256).

Per-board rows, the per-run records and the load readings are in the .json beside this file (per_board, per_run, load). Written by scoreboard/tools/gain_place_suite_e7.py; champions.json and evaluated.txt are not touched.
