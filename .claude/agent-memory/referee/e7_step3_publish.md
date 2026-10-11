---
name: e7-step3-publish
description: How e7's floors, bars and place-v1 gains were published from composed runs (pcb-cead, closed): composers, thin twins, RULES-first witness, order of commands, what moved from e6
metadata:
  type: project
---

Release e7 step 3 (pcb-cead, closed 2026-10-11): dev-v2, dev-v1 and place-v1 are published under e7 from stored
boards scored again; nothing was routed. Handoffs: comms/handoffs/referee/2026-10-11-pcb-cead.md and -step2.md.

**What worked:** materialise the composed runs as real run folders, then run the old arithmetic unchanged on them.
- dev: `compose_e7.py` writes `runs/eval/fr-keepout@v21-e7-c{1,2,3}/{dev-v2,dev}`; twins `noise_e7.py`,
  `rows_e7.py` (private copies of noise_e6.py / rows_e5.py with names overwritten).
- place-v1: `compose_place_e7.py` writes `runs/eval/<stored id>-e7/place-v1` for the 8 stored p1 runs (a board
  with no routed board keeps its P0 row, T2 = 0); twins `noise_place_e7.py`, `gain_place_e7.py`,
  `gain_joint_search_v2_e7.py`; shared names and helpers in `place_e7.py` (`swap()` requires the old label exactly
  once, `record()` refuses rows that are not the composer's bytes, `rules_copied()`).
- A report tool that lived under runs/ (git-ignored) is pinned as a byte copy in scoreboard/tools/ with its sha256
  (`joint_search_v2_p1_report.py`); the twin redirects its file reads and counts that each redirect is hit once.

**Why:** the bead's rule R1 (a twin changes the row source and the label only) is easiest to show when the old
arithmetic runs unchanged on folders of the old shape. A check that cannot fail on composed folders is listed
under "checks replaced" in the report, never dropped silently.

**How to apply (a later release that re-scores stored boards):**
- Order: composer → noise twin → gain twins → rows_e7.py, each with `--check` first; a second write must give the
  same bytes (`sha256sum -c runs/referee/e7-step3/{place,rows,noise}.sha`).
- Gain reports: copy the RULES section from the old report and record time + sha256 BEFORE any tool reads a new
  row (`runs/referee/e7-step3/rules_heads.py`, refuses to overwrite); the twin stops if the section differs.
- P0 need not be computed again when eval/placement.py's import closure (5 files) has the same blobs at both
  release commits: the composer checks by git diff and the report lists it as a replaced check.
- Reference rows (dev): `runs/referee/e7-step3/ref_pairs.py`, then `run_call.py <label> step3-ref`.
- A new champions block moves the old one under "previous": tests reading the live block need a walker
  (`e6_block()` in test_rows_e6.py). place-v1 has no champions entry; the bar is in baselines/ only.
- e7 against e6 on stored boards: dev-v2 only prog-cc-100mA moved; dev-v1 0; place-v1 0 of 222 rows. So every
  place-v1 number under e7 equals p1's (floor .005, grid bar .722373, placement-v4 yes by rules 1 and 3,
  joint-search-v2 yes by rules 1, 2, 3): the same routing spread read again, not a new measurement.
- Cost: each of the two steps took most of a step's budget; tests for all place twins fit one file
  (test_place_e7.py: pure `compose_row` cases, tmp-tree `record`, published-file checks, skips without runs/).
- Bash refuses python heredocs that mix braces and quotes: write a script file under runs/referee/ instead.

Related: [[e7-release-step2]], [[noise-floor-files]], [[place-v1-p1-run]].
