---
name: place-v2-step1
description: place-v2 suite release step 1 (pcb-g10x) ended PATCH ONLY on 2026-10-11 — where the patch and scratch tree are, the commands, and the four lessons (null uuid, cap sentence, rule hash before measuring, PLACEMENT list is pinned)
metadata:
  type: project
---

place-v2 (second placement suite, rule B, scorer p1 unchanged) step 1 ended **PATCH ONLY** on 2026-10-11 (pcb-g10x,
still in progress): 35 of the builder's 36 boards kept, bikedar_bikedar dropped (clause 3, one invalid_outline error
of the board itself). Patch `runs/referee/place-v2-draft/place-v2.patch` against HEAD 150bf8b, sha256 9d1a619b…6d24;
suite file sha256 de7d9abe…eb75b. eval/ was not touched. Follows [[second-placement-suite-request]].

**Why:** two stops at once: the step's call limit, and the lead's rule that test_p1_release.py may change only in
its PLACEMENT list (which cannot work, see lesson 4). The patch proposes a new tuple `PLACE_V2` joined into EXEMPT;
the lead must say yes before it goes into the tree.

**How to apply:** next step = sha256sum the patch, guard on the hidden-test task, `git apply --check`, `git apply`,
all eval/tests in the tree, `uv run python -m eval.make_place_v2 --check`, `git diff --stat` on p1's six files,
both waiting patches' `--check` again. Red test: `git apply -R`. Then step 2 (RELEASES line) only on the lead's order.

Commands (scratch worktree `runs/referee/place-v2-draft/tree`, links to data/boards and runs):
- `python3 runs/referee/place-v2-draft/run.py measure|build|check|tests [paths]` (16 s to measure 36 boards;
  all eval/tests 183 s)
- `python3 runs/referee/place-v2-draft/apply_edits.py` = the two edits of existing files from HEAD's bytes, the
  patch, and the apply checks of the waiting patches on a temp copy (one JSON line, apply_edits.json)

Lessons:
1. KiCad's DRC writes the null uuid (all zeros) for "no second item", and a footprint can carry the null uuid as
   its own. A split of DRC items by owning footprint must leave the null uuid out, or a board-only item is filed
   under a part. Add a check that can fail the other way (the same item found again on a placed board).
2. A "fails closed at the report cap" sentence must be about types that hold counted (error) items. Warning-only
   types (silk, text height, library footprint) hit 199 on many boards: my first text dropped 6 of 36 for nothing.
3. Write the rule file's sha256 before the first measurement; when a sentence changes after, keep the first
   module, log and measure file aside and say both counts in the note (30 → 35 here).
4. eval/tests/test_p1_release.py pins PLACEMENT to 15 names and to p1's release bytes: a new suite's files can
   never be added to that list. They need their own tuple inside EXEMPT.
5. Budget: rule + measure + two corrections took about 33 calls, the tests came last and hit the limit. Write the
   test file in the same call as the module, and run the three nearest test files before the whole suite.
