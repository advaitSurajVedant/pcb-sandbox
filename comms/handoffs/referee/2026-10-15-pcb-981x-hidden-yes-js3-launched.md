# Referee handoff 2026-10-15 (cycle 20261015-205937-c1): v25 hidden test YES recorded; joint-search-v3 screen job running; v30 plan ready

done:
- pcb-981x Step C: bare `tools/holdout --status promote-fr-keepout-v25-20261015-182655` at 21:17 -> yes (209 boards).
  Recorded hidden_test {"decision": "promote-fr-keepout-v25", "need": "not-worse", "answer": "yes"} + hidden_test_note
  + hidden_test_task in scoreboard/reports/e9-dev-v25-confirm.json (runs/referee/pcb-981x/record_hidden.py, writes
  once) and the .md (summary paragraph + section "Hidden test"). October 4 of 4. champions.json unchanged.
  pcb-981x stays open: the promote needs the lead's ruling with both halves (yes + the human's clean counts).
- pcb-u99l job 2 LAUNCHED 21:18: e9-u99l-js3-20261015-211835 (joint-search-v3 @e609f38, registered command checked,
  HEAD 1a94b35a, e9_tree_rule ok e9+h3, cpus 8-15,24-31, load 0.96). Job 1 took 18 min.
- pcb-3pzo (screens v30): plan runs/referee/pcb-3pzo/screen.json + spec, made by make_plan.py; dry run problems [].

next:
1. Poll `tools/gpu-run --status e9-u99l-js3-20261015-211835`. When exit 0: table + word (no rows read before):
   uv run python scoreboard/tools/e9_tables.py place-v2-rs scoreboard/reports/e9-screen-joint-search-v3-table
     runs/eval/placement-v4-place-v2-rs-e9-r1/place-v2-rs::7b1df7f2 runs/eval/joint-search-v3-place-v2-rs-e9-r1/place-v2-rs::1a94b35a
   uv run python scoreboard/tools/e9_screen.py scoreboard/reports/e9-screen-joint-search-v3-table.json
     scoreboard/reports/e9-screen-joint-search-v3 placement-v4-place-v2-rs-e9-r1 joint-search-v3-place-v2-rs-e9-r1
   Then close pcb-u99l with both words (v6 SCREEN FAIL already) and append joint-search-v3 to evaluated.txt only if
   it is in registry/pending.txt (it is not now; v6 was not either).
2. Then launch v30 BARE: `tools/gpu-run e9-v30-screen uv run python eval/jobs/aa_runs.py runs/referee/pcb-3pzo/screen.json`
   (check no job on 8-15,24-31 first; runs/wt/e9-v30-screen absent). About 56 boards x 300 s / its job count.
3. When v30 ends: e9_tables.py dev-v2-rs on v30 r1 + v25 r1-r3, word by the bead's SCREEN rule vs v25's every-run 35
   (needs a dev-suite screen tool: rules in its docstring BEFORE reading v30 rows; copy verdict_b.py's A/B shape).
4. If the lead rules promote for v25: set_champion.py, then the champion A/A + noise publish.

problems: none. The clean-count half of the promotion stays with the human (request pcb-qbfk).
