# Handoff: pcb-cead, release e7 step 3, step 2 of 2 (place-v1 under e7) — referee, 2026-10-11, cycle 20261011-111056-c1

task: pcb-cead publish e7's floors and bars          status: CLOSED (A and the dev part of C in step 1, 95b03f7;
B = place-v1 and the place-v1 part of C in this step). Routed nothing, placed nothing, no eval/ edit (git status of
eval/ and router/ empty, VERSION e7), no hidden-test call, champions.json unchanged (same sha256 before and after).

did:
- Item 0 passed (11:22, load1 0.20; 834 of 834 re-scored rows witnessed; no job running).
- RULES first: the RULES sections of the two gain reports were copied byte for byte from the p1 reports at 11:25:43,
  before any tool read an e7 row of place-v1 (runs/referee/e7-step3/rules_heads.json: time and sha256). Both gain
  twins stop if that section is not the p1 report's.
- compose_place_e7.py: the 8 stored p1 runs as run folders runs/eval/<stored id>-e7/place-v1 (rows.jsonl, meta.json,
  summary.json, COMPOSED.json, one link per board to the stored board folder) and
  runs/referee/e7-step3/place-composed-record.json. 222 rows scored again (grid 26 x 3, placement-v4 34 x 3,
  joint-search-v2 34 + its 8 re-run pairs), 24 stored P0 rows (grid: 8 boards a run with no routed board; rows with
  T2 = 0 by the place-v1 rule). 0 problems.
- P0 is the stored P0: eval/placement.py and the 4 eval modules it imports are the same blobs at fdd5eef as at
  c7abc45 (git diff, checked by the composer on every run). Listed under "checks replaced".
- Twins (row source and label only, R1): noise_place_e7.py (of noise_place_p1.py), gain_place_e7.py (of
  gain_place_p1.py), gain_joint_search_v2_e7.py (of the p1 report's own tool, pinned as a byte copy in
  scoreboard/tools/joint_search_v2_p1_report.py, sha256 b01fe7e8...; its 8 re-run pairs used as the gate 2 report
  used them). Shared names and helpers: place_e7.py.
- C: place-v1 lines in the "e6 to e7" section of scoreboard/reports/2026-10-11-e7-bar-and-floor.md (+ JSON key
  e6_to_e7_place_v1), written by rows_e7.py. The dev numbers, bar files and champions.json kept their bytes.
- --check of the 5 tools exits 0; a second write of all 5 gave the same bytes (sha256sum -c
  runs/referee/e7-step3/{place,rows,noise}.sha). tools/q uv run pytest -q scoreboard/tests passes (1 skip, as before).

results (Referee, evaluator e7 beside p1, place-v1, 34 boards; stored boards scored again, nothing routed):
- e6 to e7: 0 of 222 rows scored again have another tier vector (T0..T5, clean, flags) than their stored e6 row; 0
  kinds fields cleared; 0 summary keys differ. The pad-model request named PWRmeter_PWMeter and predicted no key
  moves: so it is. No changed board, so none the pad model does not explain.
- Floor .005 (grid SE .001002, 6 noisy boards; placement-v4's own SE .000245). As under p1.
- Grid bar (grid packing + the pin): mean T2 .722373 (runs .722338, .722505, .722275); P0 fails 8 in each run.
- placement-v4 (3 runs, means .99452, .99452, .99482) against the grid bar: line_gain YES by rule 1 and rule 3
  (rule 1 +.272247 against .01; rule 2 does not hold: 12 boards newly clean, 1 lost; rule 3: 11 boards up by .10
  or more, 0 beyond the fall bound). Guard holds.
- joint-search-v2 (mean T2 .997957, clean 22 of 34) against the grid bar: line_gain YES by rules 1, 2 and 3 (rule 1
  +.275584 against .01; rule 2: 14 newly clean, 0 lost; rule 3: 11 up, 0 beyond the fall bound). Gate 2 read again:
  yes (decided on the p1 report; this reading decides nothing new). Against placement-v4: B1 no (+.003337), B2 yes,
  B3 no; clean 22 against 19.
- Every number above equals the p1 report's. That is what 0 changed rows must give; it is not a second measurement
  of the routing spread: the floor is p1's routing spread read again, load marks of the stored runs included (grid
  aa2 waves 4, 5; placement-v4 aa3 waves 4, 5, 6).

limits (say them when quoting):
- E0 under e7 holds for the tier vector only (pcb-37dp): the KiCad DRC JSON is the routing-time file of the same
  board, reached through the composed folders' links.
- No reference run of place-v1 under p1 or e7. No hidden-test answer for any placement or search version (h1 is
  released but its plumbing check has not run).
- The first shape probe of this step printed one stored e6 pair (a p1 value already published); no e7 tier was read
  before the RULES were written.

files: scoreboard/tools/{compose_place_e7,place_e7,noise_place_e7,gain_place_e7,gain_joint_search_v2_e7,
  joint_search_v2_p1_report}.py and rows_e7.py (place-v1 lines); scoreboard/tests/test_place_e7.py;
  scoreboard/noise/e7-place-v1.json; scoreboard/baselines/grid-e7-place-v1.json;
  scoreboard/reports/2026-10-11-place-v1-e7-noise.{md,json}, 2026-10-11-placement-v4-vs-grid-place-v1-e7.{md,json},
  2026-10-11-joint-search-v2-place-v1-e7.{md,json}, 2026-10-11-e7-bar-and-floor.{md,json}.
commands that worked (in this order; each with --check first):
  uv run python scoreboard/tools/compose_place_e7.py ; uv run python scoreboard/tools/noise_place_e7.py
  uv run python scoreboard/tools/gain_place_e7.py ; uv run python scoreboard/tools/gain_joint_search_v2_e7.py
  uv run python scoreboard/tools/rows_e7.py ; sha256sum -c runs/referee/e7-step3/place.sha
checks replaced (R2; listed in each report, place_e7.CHECKS_REPLACED): summary = summarize(rows); the rows' evaluator
  label; P0 under e7; KiCad DRC JSON by links; recorder loads, marks and times; t1_kinds / t3_kinds.

next:
- pcb-9a43 (P0): the request for a second placement suite (pcb-msfx is closed; its table is the input).
- pcb-fq8p: fr-keepout-v22's verdict under e7 (bar and floor: step 1's files).
- pcb-tfe9: placement-v5 can be read now (grid bar and floor under e7 are published; the line's best to compare
  with is placement-v4's 3 composed runs, runs/eval/placement-v4-place-v1-p1{,-aa2,-aa3}-e7). A fresh placement-v5
  run is scored by e7 itself, so its rows need no composing.
- No playbook draft written: the procedure is in agent memory (e7_step3_publish.md); write one if an e8 comes.
