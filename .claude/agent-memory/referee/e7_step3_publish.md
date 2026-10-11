---
name: e7-step3-publish
description: How e7's floors and bars were published from composed runs (pcb-cead): compose_e7.py run folders, thin twins, reference re-score, what is left for place-v1
metadata:
  type: project
---

Release e7 step 3 (pcb-cead, 2026-10-11): the dev suites are published under e7; place-v1 (part B) was left for
step 2 (see comms/handoffs/referee/2026-10-11-pcb-cead.md for its plan).

**What worked:** materialise the composed runs as real run folders (`scoreboard/tools/compose_e7.py` writes
`runs/eval/fr-keepout@v21-e7-c{1,2,3}/{dev-v2,dev}` with results.jsonl, summary.json and a link per board to the
routing run's s0 folder, plus `runs/referee/e7-step3/composed-record.json`). Then `noise_e7.py` and `rows_e7.py`
are thin twins: they load noise_e6.py / rows_e5.py as private copies and overwrite names only. Later tools
(bar pairing, verdict re-run) can read the composed runs like any run.

**Why:** the bead's rule R1 (a twin changes the row source and the label only) is easiest to show when the old
arithmetic runs unchanged on folders of the old shape. A check that cannot fail on composed folders is listed
under "checks replaced" in the report (noise_e7.CHECKS_REPLACED), never dropped silently.

**How to apply:**
- Order: `compose_e7.py` → `noise_e7.py` → `rows_e7.py`, each with `--check` first; a second run must write the
  same bytes (`sha256sum -c runs/referee/e7-step3/{noise,rows}.sha`).
- Reference rows: `runs/referee/e7-step3/ref_pairs.py`, then `run_call.py <label> step3-ref`; those tables are not
  in rows_map.json and their `head.what` is the pairs file path.
- A new champions block moves the old one under "previous": tests that read the live block need a walker
  (`e6_block()` in test_rows_e6.py, as `e5_block()` in test_rows_e5.py). Do this in the same step.
- e7 against e6 on stored boards: only prog-cc-100mA moved on dev-v2 (as the pad-model request said), 0 on dev-v1.
- Cost: this part took most of a step's budget. Plan place-v1 (three tools: noise, gain, and joint-search-v2's
  own report.py) as a full step, composer first.
- Bash refuses python heredocs that mix braces and quotes: write a script file under runs/referee/ instead.

Related: [[e7-release-step2]], [[noise-floor-files]], [[place-v1-p1-run]].
