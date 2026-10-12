---
name: place-v2-step1
description: place-v2 suite release (pcb-g10x) — step 1 is IN TREE since 2026-10-11 22:34 (35 of 36 boards, suite sha de7d9abe); what step 2 needs, the apply-step commands, and the lessons (null uuid, cap sentence, rule hash before measuring, PLACEMENT list is pinned, call lines count every call)
metadata:
  type: project
---

place-v2 (second placement suite, rule B, scorer p1 unchanged): step 1 is **IN TREE** (2026-10-11 22:34, pcb-g10x,
still in progress). 35 of the builder's 36 boards kept, bikedar_bikedar dropped (clause 3, one invalid_outline error
of the board itself). Applied patch `runs/referee/place-v2-draft/place-v2.patch` (sha256 9d1a619b…6d24, 5 files);
`eval/suites/place-v2.json` sha256 de7d9abe…eb75b. Whole eval/tests in the main tree: 312 passed.
Follows [[second-placement-suite-request]].

**Why:** the first session ended PATCH ONLY (call limit, and the lead's rule "only the PLACEMENT list" could not
pass, lesson 4); the lead said yes to the tuple `PLACE_V2` inside EXEMPT and to both rule sentences (21:50).

**How to apply:** step 2 (ordered by the lead) = the release note (35 boards, suite sha256, the departure paragraph
"byte copies of the stored conversion, pinned by hash", both rule sentences with counts 30 and 35, bikedar and why)
and the RELEASES line naming the commit that first holds the suite file
(`git log --diff-filter=A --format=%h -- eval/suites/place-v2.json`). Read the bead for a stop note first. Then
`git worktree remove --force runs/referee/place-v2-draft/tree` (keep the first-rule files beside it). Step 3 on =
the grid's 3 runs by playbook run-place-suite-waves. The two waiting patches (see [[holdout-place-path]],
[[rule-a-null-champion]]) still pass `git apply --check` on this tree.

Commands:
- scratch: `python3 runs/referee/place-v2-draft/run.py measure|build|check|tests [paths]`, `apply_edits.py`
- apply step (each a plain command, no `echo "rc=$?"`): `git apply --check P`, `git apply P`,
  `diff -r -q eval <scratch>/eval -x __pycache__ -x .pytest_cache`, tests, `uv run python -m eval.make_place_v2
  --check`, `git apply -R --check P` after the tests (the tree still holds the patch's bytes)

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
6. A lead's line "claim the next bead if this ended within N calls" counts every tool call of the step (opening
   reads, checklist writes, a refused call). The apply was 10 calls proper but ended at call 18 of 15, so the
   main item was not claimed. Chain plain commands with `;` in one call (guards in one, the three apply checks
   in one) and write the note file while the tests run.
