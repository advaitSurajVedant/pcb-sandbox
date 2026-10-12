task: pcb-z8hh [placement] Hidden test for gate 3 of the placement line     status: CLOSED (answered yes)
did:
- First call, bare: tools/holdout --status gate3-placement-v4-20261011-174956
  -> "(gate3-placement-v4, need better): yes (18 boards)". Read 2026-10-11 18:43 (cycle 20261011-183216-c1).
- Bare tools/holdout --status after it: this month 2 of 4 runs (plumbing runs are listed, not counted).
- bd note HIDDEN TEST ANSWERED (word, 18 boards, time) before any edit.
- Record in placement-v4's e7 report (md and json), written by its generator so a regeneration keeps it:
  scoreboard/tools/gain_place_e7.py now holds HIDDEN_TEST (decision, need, answer: the three words only) and
  HIDDEN_NOTE (run id, launch 17:49:56, end between 18:09:40 and 18:43:45, 18 of 209 boards, releases e7 + p1 + h1
  at fdd5eef, the month's count, the sentence on what the 18 are).
- Checked against the copy from before (runs/referee/holdout-place/answer/): the .md differs in the one hidden_test
  line; the .json in 5 keys (hidden_test, hidden_test_note, hidden_test_task, gate3, champions_json); every number
  and the RULES section equal. The p1 report of the same comparison is untouched.
- 2 new tests in scoreboard/tests/test_place_e7.py (the record holds only the three keys and stands once in the
  .md; the note holds no score). The first failed on the old report before the regeneration. scoreboard tests: pass.
results (the Referee's): hidden_test = {"decision": "gate3-placement-v4", "need": "better", "answer": "yes"}.
  Nothing else exists: no per-board result, no mean; nothing under the hidden folders or the run's output was read.
not done, on purpose: scoreboard/champions.json unchanged (sha256 2f05b5a5... before and after); gate 3 is not
  decided here (the lead's PLAN applies it); no run for joint-search-v2; no second run for this decision.
files: scoreboard/tools/gain_place_e7.py, scoreboard/tests/test_place_e7.py,
  scoreboard/reports/2026-10-11-placement-v4-vs-grid-place-v1-e7.json and .md, runs/checklists/referee.md,
  runs/referee/holdout-place/answer/ (the two report files as they were), this handoff.
commands that worked:
  tools/holdout --status <run id>            (bare; a finished line prints the answer and the board count, no times)
  uv run python scoreboard/tools/gain_place_e7.py     (rewrites the report from the stored e7 rows; about 2 s)
  tools/q uv run pytest -q scoreboard/tests -rf
dead ends: none.
budget: about 30 tool calls (the plan said about 15; the extra went into the generator edit and its two tests).
for the lead's PLAN (remarks, not results):
- 18 boards decide this yes. The request estimated about 9, program.md line 142 about 40; I did not look for the
  reason (it would mean reading the run).
- By program.md line 139 a board with no legal placement counts T2 = 0 for that side. On place-v1 the grid has
  no placement on 8 of 34 boards; how much of the hidden yes is "the grid does not fit" is not known to anyone.
- A promotion step has its own hidden-test call in my brief (need not-worse, decision promote-placement-v4). It
  would ask the same two sides on the same boards with a weaker threshold, and spend run 3 of 4 of the month.
  Whether the gate 3 yes stands for it is the human's rule to read, not mine: say which in the PLAN.
- joint-search-v2's gate 3 run: the same order as this one (cmp, guard, rehearsal, two load readings, one launch),
  its own decision name, only after a PLAN. Its reference is the place-v1 champion at that time.
next:
- registry/pending.txt and the ready list, as the next cycle's start says. Open on my side: the release request
  for letter A (comms/rfc/2026-10-11-promote-comparison-release.md) and the second placement suite request
  (pcb-nhak) wait for the human.
