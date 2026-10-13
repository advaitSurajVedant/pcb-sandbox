---
name: g1-release-steps
description: Release g1 (promote comparison, pcb-sy38) in 3 steps; step 0 done 2026-10-13 (tool tests independent of the live eval/ tree); rehearsal vehicle, e7_compare helper, expected-red list, what step 1 and 2 need
metadata:
  type: project
---

pcb-sy38 = release g1 of the promote comparison (request comms/rfc/2026-10-11-promote-comparison-release.md,
accepted). Three Referee steps, 45 calls each. See [[rule-a-null-champion]] for the request and the patch.

- STEP 0 DONE 2026-10-13 05:59 (handoff 2026-10-13-pcb-sy38-step0.md): scoreboard tests 488 -> 497, 0 failed in the
  main tree; in the scratch tree with the patch uncommitted only the artefact test fails; each of the 30 passes.
- STEP 1 DONE 2026-10-13 06:28 (handoff 2026-10-13-pcb-sy38-step1b.md; 22 calls): patch applied in the main tree on
  HEAD 5340b0f; eval tests 337 / 0 failed (183 s), canary gate 21 of 21, controls 7, no false positive (57 s),
  scoreboard tests 497 / 0 failed / 1 skip; both bead notes written (STARTED before the apply, TESTS PASSED after).
  The driver's commit of that step = the release commit (find it: git log -1 --format=%h -- eval/compare.py).
  Blob ids with the patch in: PROTOCOL.md b23c463, compare.py c6d013a, test_compare.py cc90e25,
  test_p1_release.py 42915d7. Commands: `uv run pytest -q eval/tests --junitxml=...`,
  `tools/q uv run python -m eval.run_canaries <out dir>`, `uv run pytest -q scoreboard/tests -rs --junitxml=...`.
- STEP 2 NEXT: start rule = failed set is a subset of runs/referee/pcb-sy38/expected-red-after-commit.txt (one test:
  test_decide_place_v1_e7.py::test_the_tree_guard_passes_on_HEAD); RELEASES line; null run from the released
  module; R7 amendment 3 as runs/referee/pcb-sy38/ruling-r7.md point 5 names it; the dev guards and
  place_v2_tree_rule.py accept g1's four files at the release commit's blob ids.

**Why:** step 1 was tried on 10-13 05:16 and taken back: 30 scoreboard tests failed in any step that edits eval/,
because tests of closed tools read the live eval/ tree (git status, live eval.compare).

**How to apply:**
- A test of a closed tool never reads the live eval/ tree: hand the guard's reading in (monkeypatch the tool's
  tree reading or its git()), and take e7's comparison from scoreboard/tools/e7_compare.py (git show
  fdd5eef:eval/compare.py, blob id checked). The guard keeps its own tests on made-up tree states. A stop that must
  be seen = ONE test that reads HEAD (never the working files), listed as expected red beforehand.
- Rehearse an eval/ change with runs/referee/pcb-sy38/rehearse.py a|b (scratch worktree under $TMPDIR + a `runs`
  link + the main tree's interpreter; never apply in the main tree to try). Its third run models the committed
  state with a stand-in for git on PATH (a prediction aid, say so).
- Before ordering or promising "all tool tests pass" for a step that edits eval/: search every scoreboard tool that
  calls git status or imports eval live (my one-test prediction at step 1 was wrong by 29).
- Many exact text edits = one apply script that checks every "found once" before writing (2 calls, not 8).
- Budget: 23 of 41 calls went to reading before the control. Read the three test files whole first, design once.
