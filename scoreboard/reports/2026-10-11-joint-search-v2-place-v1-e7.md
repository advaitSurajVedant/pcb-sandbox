# joint-search@v2 on place-v1 under e7: gate 2 read again, line_gain (A), against placement-v4 (B)

Task pcb-cead (release e7 step 3, part B), 2026-10-11. Scorer p1 beside evaluator e7; inner router fr-keepout v21 (f5d8428).
Candidate: joint-search@v2, registered code 4caa5f9, scored as a placer. Its 34 first-run rows and its 8 re-run rows are used exactly as its gate 2 report used them (R3).
Gate 2 was decided on the p1 report (pcb-l40); it is read again here under e7 and decides nothing new.

Under e7 the rules below are the p1 report's, copied byte for byte (section RULES, from scoreboard/reports/2026-10-11-joint-search-v2-place-v1-p1.md).
They are read with these substitutions only, fixed here before any e7 row of place-v1 was read (pcb-cead, R1 and R3):
- "scoreboard/baselines/grid-p1-place-v1.json" = scoreboard/baselines/grid-e7-place-v1.json (the grid's 3 runs under e7);
- "scoreboard/noise/p1-place-v1.json" = scoreboard/noise/e7-place-v1.json (floor and per-board spread under e7);
- each run "runs/eval/<id>" = its e7 run "runs/eval/<id>-e7": the same placed and routed boards with the tier vector
  eval.metrics.tiers() gives under e7 (scored again in pcb-iy84; nothing routed or placed again: letter A of the
  pad-model request); a row with no routed board stays the suite's P0 row (T2 = 0);
- "the sha256 published with the bar or the noise file" = the e7 run's rows file as published in the two e7 files;
- "evaluator e6" = evaluator e7 (release commit fdd5eef); the placement scorer stays p1 (c7abc45).
Which runs count, the pairing, the means, the guard, the three Gain rules and their thresholds are unchanged.
The hidden test is not asked in this task (pcb-cead names it "not in this bead"); scoreboard/champions.json gets no
place-v1 entry here.

## RULES (written 2026-10-11 01:22, after wave 1 of 10 and before any T2 of this run was read)

Copied from the task (pcb-l40) and from the RULE block of pcb-66e. Until this section was on disk only status
fields and times of the rows were printed (P0, placer status and seconds, router status and seconds).

Re-run list (item 2), made from the sha256 and status fields only, run once as joint-search-v2-place-v1-p1-rr with
the same command: (a) every board whose sha256.placed differs from placement-v4's
(tests/data/placement_v4_sha256.json), (b) every board with a P0, T0 or T1 failure or an error row.

Gate 2 (joint-search; the ledger's milestone: "a version with place moves switched on runs on every place-v1 board
inside 600 s with P0 passed and no T0 or T1 failure"):
- yes if there are 34 rows, P0 on 34, placer ok on 34 (so inside the 300 s cap), no T0 or T1 failure, no error row.
- A board that fails and passes in the re-run: both rows are reported; the gate reads the re-run row only if the
  first row's cause is a cap hit in a wave marked for load, named from its log; otherwise no.

Comparison A (the rule's comparison, against the suite's bar; line_gain is A's verdict):
- All 34 place-v1 boards are real boards. Bar per board: scoreboard/baselines/grid-p1-place-v1.json as published
  (grid packing + the pin, mean of the grid's 3 runs). Floor and per-board spread: scoreboard/noise/p1-place-v1.json.
- Candidate value per board: the first run's row; for a re-run board the mean of its two rows, and clean = clean in
  both rows. Clean on the grid = as in pcb-66e (rule 2 below).
- Guard: a P0, T0 or T1 failure on any joint-search-v2 row = line_gain no (program.md: never a gain).
- Gain rule 1: the mean T2 rises by at least max(floor, min(.01, (1 - bar mean) / 4)). The threshold is written as a
  number, and the rise with and without the rows marked for load; the verdict uses all rows.
- Gain rule 2: count and name the boards clean on joint-search-v2 and not clean on the grid in any run; count and
  name the boards clean on the grid in any run and not clean on joint-search-v2. It holds with 2 or more of the
  first and none of the second. The grid's 3 stored runs and the candidate's re-run stand for the rule's re-run.
- Gain rule 3: name the boards that rise by .10 or more, and the boards that fall by more than max(.03, 3 x the
  board's spread in the noise file). A fall beyond that = it is reported and there is no verdict (the rule's re-run
  would be a routing run: the lead orders it).
- line_gain = yes if the guard holds and any one rule holds; the rules that hold are named.

Comparison B (for the method ledger; not a line_gain), against placement-v4: per board the mean T2 of its 3 stored
runs (runs/eval/placement-v4-place-v1-p1, -aa2, -aa3: place-v1/rows.jsonl); clean on v4 = clean in 3 of 3.
- B1: the mean T2 rises by at least max(.005, min(.01, (1 - v4's mean) / 4)); the number is written.
- B2: 2 or more boards clean on v2 (both rows) that are clean on v4 in none of its 3 runs, and no board clean on v4
  in 3 of 3 that is not clean on v2.
- B3: a board up by .10 or more in both rows while none falls by more than max(.03, 3 x the standard deviation of
  v4's 3 values on it).
- B1, B2, B3 are answered yes or no with board names; no guard failure may stand beside a yes.

No hidden test: this is gate 2, and p1 has no hidden-test path.

<!-- results below: written by scoreboard/tools/gain_joint_search_v2_e7.py; everything above this line was written first -->
## RESULTS (generated by scoreboard/tools/gain_joint_search_v2_e7.py: the p1 report's tool, unchanged, on the e7 rows)

**Gate 2: yes.** Rows 34 of 34, P0 ok 34, placer ok inside 300 s 34, T0 failures 0, T1 failures 0, error rows 0, router not ok or censored 0; the 8 re-run rows: failures 0. Longest placer + router on a board: 489.9 s (the milestone's 600 s).

line_gain: yes (rule: rule 1 and rule 2 and rule 3 (rule 1: mean T2 +0.275584 against 0.010000; rule 2: 14 boards newly clean, 0 lost; rule 3: 11 boards up by .10 or more, 0 beyond the fall bound); vs: grid packing + the pin (bar scoreboard/baselines/grid-e7-place-v1.json, p1 beside e7, place-v1))

### Comparison A (against the grid bar)

- Guard holds: yes. Candidate mean T2 0.997957 (first run alone 0.998209), bar 0.722373, floor 0.005.
- Rule 1: holds. Threshold 0.010000; rise +0.275584; without the 8 boards marked for load (the grid's in the noise report, this run's: 0) +0.347234.
- Rule 2: holds. Clean on joint-search-v2 and on the grid in no run: 14 (AVR-ISP_level-shifter_AVR-IS, Amiga-A1012-PCB_Amiga-A1012, Arduino_Lipo_Storage_Dischar, AzizLight_AzizLight, Biscay_Blueeye_sipm-comp, SynthDrumTrigger_Synth_Drum_, a123-battery-integration_BCM, boards_shift-register-demo-v, boatcontrol_NonLatchingNO30A, kitspace_led_driver, led_array_atmega8_led_array, one-shift-register_one-shift, rgb-led_rgb-led-v2, two-daisy-chained-shift-regi). Clean on the grid in a run and not on joint-search-v2: 0 (none).
- Rule 3: holds. Up by .10 or more: 11 (74Logic_SA_ADC_SA-ADC, AVR-ISP_level-shifter_AVR-IS, Arduino_Lipo_Storage_Dischar, AzizLight_AzizLight, E202VAR-Natural-Radio-Receiv, SynthDrumTrigger_Synth_Drum_, boards_shift-register-demo-v, boatcontrol_NonLatchingNO30A, cat-trainer_teensy_base_pcb, led_array_atmega8_led_array, one-shift-register_one-shift). Beyond the fall bound: 0 (none).
- Boards up / down / same against the bar: [22, 0, 12].

### Comparison B (against placement-v4, 3 stored runs; for the ledger, not a line_gain)

- v4 mean T2 0.994620, joint-search-v2 0.997957; clean: v4 in 3 of 3 19, v2 22 of 34.
- B1: no. Threshold 0.005000; rise +0.003337 (without the 12 boards of v4's marked waves +0.005031).
- B2: yes. Clean on v2 (every row) and on v4 in none of 3: 3 (a123-battery-integration_BCM, kitspace_aquarius, rgb-led_rgb-led-v2); of them with one row only (v4's placement, not re-run): none. Clean on v4 in 3 of 3 and not on v2: 0 (none).
- B3: no. Up by .10 or more in both rows: none. Beyond the fall bound: none (a single row beyond it: none).
- Boards up / down / same against v4's mean: [5, 1, 28].

### The 8 boards with another placement than placement-v4's (first run), each run twice

| board | returned (run, re-run) | same placement in both | T2 | T3 | clean | deleted copper | v4 T2 x3 | v4 T3 x3 | v4 clean x3 | v4 deleted x3 |
|---|---|---|---|---|---|---|---|---|---|---|
| 74Logic_SA_ADC_SA-ADC | icm4, v4-spread2 | no (re-run = v4) | 1.0, 0.997768 | 96, 96 | 0, 0 | 0, 0 | 0.997768, 0.997768, 0.997768 | 96, 96, 96 | 0, 0, 0 | 0, 0, 0 |
| Biscay_Blueeye_sipm-comp | icm4, v4-spread2 | no (re-run = v4) | 1.0, 1.0 | 0, 0 | 1, 1 | 0, 0 | 1.0, 1.0, 1.0 | 0, 0, 0 | 1, 1, 1 | 0, 0, 0 |
| E202VAR-Natural-Radio-Rece | spread0, spread0 | yes | 1.0, 1.0 | 11, 11 | 0, 0 | 0, 0 | 1.0, 1.0, 1.0 | 14, 14, 14 | 0, 0, 0 | 0, 0, 0 |
| a123-battery-integration_B | icm4, icm4 | yes | 1.0, 1.0 | 0, 0 | 1, 1 | 0, 0 | 0.993827, 0.993827, 0.993827 | 2, 2, 2 | 0, 0, 0 | 0, 0, 0 |
| cat-trainer_teensy_base_pc | icm4, icm4 | yes | 0.970149, 0.955224 | 2, 2 | 0, 0 | 0, 0 | 0.940299, 0.940299, 0.940299 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| kitspace_aquarius | icm4, icm4 | yes | 1.0, 1.0 | 0, 0 | 1, 1 | 0, 0 | 1.0, 1.0, 1.0 | 1, 1, 1 | 0, 0, 0 | 0, 0, 0 |
| motor-3xdrv8833-hw_ver1 | icm4, icm4 | yes | 1.0, 1.0 | 4, 4 | 0, 0 | 0, 0 | 0.928205, 0.928205, 0.928205 | 4, 4, 4 | 0, 0, 0 | 0, 0, 0 |
| rgb-led_rgb-led-v2 | spread3, spread3 | yes | 1.0, 1.0 | 0, 0 | 1, 1 | 0, 0 | 0.984615, 0.984615, 0.984615 | 2, 2, 2 | 0, 0, 0 | 1, 1, 1 |

### Also asked

- Returned state over the 34 boards (first run): {'v4-spread2': 26, 'icm4': 6, 'spread0': 1, 'spread3': 1}. The state is the last line of place/placer.log in each board's folder (the run keeps no log.json in .ps-work).
- 5 longest placer wall_s (the search; cap 300): motor-3xdrv8833-hw 262.9, 74Logic 222.5, 1-Wire-Wing-pcb 157.4, cat-trainer 154.0, RX5808 143.8.
- Routers the search killed: 0. Trials with another status than ok: {'no time': 14} (settings spread0 / spread3, first run and re-run together) on ['1-Wire-Wing-pcb_1-Wire', '74Logic_SA_ADC_SA-ADC', 'RX5808_diversityModule', 'cat-trainer_teensy_bas', 'motor-3xdrv8833-hw_ver'].
- The pick is not repeated on 2 of the 8 re-run boards (74Logic_SA_ADC_SA-ADC, Biscay_Blueeye_sipm-comp): the re-run returns v4's placement there, so their second row is a row of v4's placement.
- Against v4's mean per board, up: [['74Logic_SA_ADC_SA-ADC', 0.001116], ['a123-battery-integrati', 0.006173], ['cat-trainer_teensy_bas', 0.022388], ['motor-3xdrv8833-hw_ver', 0.071795], ['rgb-led_rgb-led-v2', 0.015385]]; down: [['RX5808_diversityModule', -0.003401]].
- Load marks: 0 calls marked (1-minute load before the 13 routing calls at most 4.0; highest value in a row 8.33). Last routing call started at minute 58.1 of the step.
- The 26 boards with v4's placement (one row each): T2 differs from one of v4's 3 runs on 1 (RX5808_diversityModule); clean differs on 0 (none). These differences are the router's, not the search's.
- Below T2 = 1 on joint-search-v2: 4 (1-Wire-Wing-pcb 0.979167, 74Logic 0.998884, RX5808 0.989796, cat-trainer 0.962687).
- DRC types at kicad-cli's cap: first run 7 boards (['silk_over_copper', 'silk_overlap']), re-run 2. Severity of those items in the boards' routed_drc.json: ['warning'] (no error type is at the cap, so no T3 count is cut).
- Checks: first-run mean T2 0.998209 = summary.json 0.998209; clean 22 = summary.json 22; placement differs from v4's exactly where the returned state is not v4-spread2: yes.
- hidden_test: {"decision": "gate3-joint-search-v2", "need": "better", "answer": "yes"}
  Hidden test (added by pcb-ne85 on 2026-10-12; the rows, gate 2 and the line_gain of this report are pcb-cead's, unchanged, and the head's sentence 'not asked in this task' speaks of pcb-cead): answered yes to 'better' (program.md lines 152-154), read at 09:41 on 2026-10-12. Run gate3-joint-search-v2-20261012-091451, launched 09:14:51 on the 209 hidden boards; the tool prints no end time (it read running right after the launch and answered at 09:41, so the run took under 27 minutes). Candidate joint-search version 2 (router/candidates/joint-search.json@e1d8e17, the place_search command; its code is the registered commit 4caa5f9) against grid packing, each followed by the pinned inner router (fr-keepout v21, f5d8428). Releases: e7 (evaluator), p1 (placement scorer), h1 (the hidden-test path for placement versions, eval/holdout_place.py; release commit fdd5eef) and h2 (the path's stand-in for uv; release commit d12108c); launched from the tree at 38c2535, whose eval/ had no commit after h2's RELEASES line (601bb12). The month's count after it: 3 of 4 runs. Boards in the verdict: 18. That is what the path's screen and keep rule left of the 209, the same count as in placement-v4's run of 2026-10-11; nothing else was read from the run, and per-board results stay private. Limits of this answer (remarks, not results). (1) The reference. By program.md line 139 a board without a legal placement counts as T2 = 0 on either side; on place-v1 the grid has none on 8 of 34 boards, and placement-v4, whose placer this search calls, already got a yes to 'better' against the grid (gate3-placement-v4). So this yes says little about the search against the plain placer, and how much of it is 'the grid does not fit' on the hidden boards is not known to anyone. (2) The search's trials. A real run prints the answer and the board count only, no count of the search's routing calls. That those calls work inside the tool rests on the practice run of the same command six minutes before the launch (holdout-plumbing-gate3-joint-search-v2-20261012-090836: 5 calls through the stand-in, 0 failed, on the 3 practice boards kept of the 4 named with --boards), not on the run itself; if they had failed there, the search would have returned placement-v4's placement without a message (seen in the rehearsal of 2026-10-11, before h2). (3) Load. The two readings before the launch were 0.56 and 0.38 and no reading was taken while the run was live. The first reading after the answer (09:41:19) was 0.67 over 1 minute, 3.89 over 5 and 4.27 over 15, so the load was above 2 for part of the run; these averages include the run's own processes, and the one builder step in that window (pcb-6nsn) routed and placed nothing by its own handoff. (4) Promotion. The human's answer of 2026-10-12 (commit 7b180e6): 'Yes: for the search method only, one hidden-test yes to "better" also counts as "not worse" for its promotion'. The promotion itself is the lead's and waits for the search's runs on place-v2.
- gate3: both parts answered yes (Gain: this report's line_gain against the grid bar on place-v1; hidden test: hidden_test); gate 3 itself is applied by the lead's PLAN, not decided here. scoreboard/champions.json: unchanged.
- E0: under e7 the tier vector only (pcb-37dp); each board's routed_drc.json and p0.json are the routing-time files, reached through the links of runs/eval/<run id>/place-v1/.

### Row source under e7, and the p1 report beside it

Rows: the stored p1 runs' placed and routed boards scored again under e7 (pcb-iy84), composed into run folders runs/eval/<stored id>-e7 by scoreboard/tools/compose_place_e7.py; nothing was routed or placed again (letter A of the pad-model request; runs/referee/e7-rescore/PLAN.md lines 34-35). A board with no routed board keeps the suite's P0 row (T2 = 0).

- e6 to e7: rows whose tier vector differs from the stored e6 row: 0 of 144 scored again in the 5 runs (boards: none).
- Beside the p1 report (scoreboard/reports/2026-10-11-joint-search-v2-place-v1-p1.json): gate 2 yes -> yes; line_gain yes -> yes; candidate mean T2 0.997957 -> 0.997957; rise against the bar 0.275584 -> 0.275584; B1, B2, B3 ['no', 'yes', 'no'] -> ['no', 'yes', 'no']; clean (v2, v4 in 3 of 3) [22, 19] -> [22, 19]; the table of changed boards equal to the p1 report's: yes.
- Gate 2 was decided on the p1 report; this reading decides nothing new.

Checks replaced (bead rule R2):
- summary.json = summarize(rows): the composer writes the summary from the composed rows, so the check cannot fail; in its place the composer compares the e7 summary with the stored run's summary.json and lists the keys that differ (place-composed-record.json: summary_keys_that_differ_from_stored)
- the rows' evaluator label: written by the composer; the witness is each row's table.json row (exit 0, evaluator e7, cap 200, three sha_ok flags), its child tier vector equal to tiers-full.json, and the child's input and routed sha256 equal to the stored row's sha256.placed and sha256.routed
- P0 under e7: not computed again; eval/placement.py and the eval modules it imports are the same blobs at fdd5eef as at c7abc45 (git diff, checked by the composer)
- KiCad DRC JSON (routed_drc.json, p0_drc.json): the routing-time reports of the same board files, reached through the composed folders' links; the re-score kept no DRC JSON (E0 is met for the tier vector only: pcb-37dp)
- the wave recorder's loads, marks and wall times, cpus and jobs: the stored runs' (no routing under e7)
- t1_kinds and t3_kinds of a row: the stored values, kept only where the e7 tier vector leaves T1, detail.shorts and detail.error_types as stored (the composer sets them to null elsewhere and lists the rows)
