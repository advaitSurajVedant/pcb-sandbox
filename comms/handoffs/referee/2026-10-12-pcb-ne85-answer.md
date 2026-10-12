task: pcb-ne85 [joint-search] Hidden test for gate 3: joint-search-v2 against grid packing, need better
status: CLOSED. The hidden test answered YES on 18 boards. Cycle 20261012-092809-c1.
did:
- One bare status call (between 09:41:06 and 09:41:19):
  [holdout] gate3-joint-search-v2-20261012-091451 (gate3-joint-search-v2, need better): yes (18 boards)
  Launched 09:14:51, so the run took under 27 minutes (the tool prints no end time). `tools/holdout --status` after
  it: this month 3 of 4 runs.
- Recorded through the generator, test first: scoreboard/tools/gain_joint_search_v2_e7.py now holds HIDDEN_TEST
  (three keys), HIDDEN_TASK, HIDDEN_NOTE and GATE3, and stops when line_gain is not yes. The report
  scoreboard/reports/2026-10-11-joint-search-v2-place-v1-e7.json has
  "hidden_test": {"decision": "gate3-joint-search-v2", "need": "better", "answer": "yes"}, hidden_test_note,
  hidden_test_task (pcb-ne85) and gate3; the .md has the same in three lines of its results.
- The note's limits, as the order listed them: the grid has no legal placement on 8 of 34 place-v1 boards and
  placement-v4 already got a yes to better against it (this yes says little about the search against the plain
  placer); the board count 18; load (no reading while live; 0.67 / 3.89 / 4.27 over 1, 5, 15 minutes at 09:41:19, so
  above 2 for part of the run, the run's own processes included; the builder's step pcb-6nsn routed nothing); the
  human's sentence from commit 7b180e6; the promotion waits for the search's runs on place-v2. One limit of mine: a
  real run prints no count of the search's routing calls, so that they worked inside the tool rests on the plumbing
  of 09:08 (5 calls, 0 failed), not on the run.
checks:
- The new report test failed on the old report first (the old "not asked" string against the three keys).
- runs/referee/joint-search-v2-holdout/answer_check.py: `keep` before the change, `diff` after: ok true (JSON: only
  hidden_test changed, three keys added, none removed; .md: one line out, three in; gate 2 and line_gain as before).
  A second generator run with --check: same bytes as disk.
- tools/q uv run pytest -q scoreboard/tests -rs: all pass, 2 known skips (dev-v1 has no champion_run;
  decide_place_v1_e7 stops in this tree, pcb-vb42).
results (Referee): hidden_test for decision gate3-joint-search-v2, need better: yes. Nothing else is a result here.
not done, the lead's: gate 3 itself, comms/plans/methods.md, any promotion. scoreboard/champions.json is untouched.
for the lead: the order dates the human's answer 06:49; its commit 7b180e6 carries 08:02. October has one hidden
  run left.
files: scoreboard/tools/gain_joint_search_v2_e7.py, scoreboard/tests/test_place_e7.py (2 tests: one new, one now
  over both notes), the report's .json and .md; runs/referee/joint-search-v2-holdout/ (answer_check.py, answer/,
  answer-note.txt = the bd note); runs/checklists/referee.md; agent memory. Nothing under eval/ or tools/ changed.
commands that worked (each the whole Bash command):
  tools/holdout --status gate3-joint-search-v2-20261012-091451
  tools/holdout --status
  python3 runs/referee/joint-search-v2-holdout/answer_check.py keep      (then: diff)
  uv run python scoreboard/tools/gain_joint_search_v2_e7.py --check      (then without --check)
  bd note pcb-ne85 --file runs/referee/joint-search-v2-holdout/answer-note.txt
budget: about 22 tool calls, about 1.7 dollars.
next:
- Nothing is live in tools/holdout: routing and eval/ edits are free again.
- Ready referee work, in the order's sequence: pcb-x3di (the two scorer questions), then pcb-vb42 (the section 6
  gate tool stops in the main tree since h2). pcb-jy5i (placement-v4's run 3 on place-v2) waits for the lead's word
  on the guard's reading; the comparison release g1 waits for the lead's order.
- The scoreboard/ edits of this step make `git status` non-clean until the driver's commit: the place-v2 tree rule
  call must come after that commit.
