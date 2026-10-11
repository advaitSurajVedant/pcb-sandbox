---
name: plan-foreground-rescore-after-fresh-job
description: PLAN that sees a release's fresh-run job end (exit 0) and must order a long foreground scoring-again step from the Referee's own plan, answer an evidence (E0) question, and find the builder a step while every line waits
metadata:
  type: feedback
---

When the Referee's next step is a table of foreground calls it planned itself (an estimate near the 90-minute step
limit), the bead points at its plan file and adds only what the plan lacks: a call ORDER by suite, a time rule, a
"no tier is read" rule, and my answers to its open points.

**Why:** PLAN c20261011-085353 (release e7 step 2b, pcb-iy84): the Referee's table was 69 minutes "not measured",
in the order dev-v2, dev-v1, place-v1. A cut step would have left dev-v1 half done and place-v1 untouched; ordered
dev-v2, place-v1, dev-v1 a cut still leaves whole suites that step 3 can use. Copying the 20 calls into the bead
would have cost a page and could drift from calls.json.

**How to apply:**
- Read first, in one call: `tools/gpu-run --status <id>` + jq of the job record (`.runs[] | {id, status, rows,
  censored, wall_s}`; keys of the record: affinity, evaluator, name, pinned, release_commit, runs). Put my reads
  with their time in the bead's INPUTS so item 0 repeats them.
- Time rule form that fits a step: "start no scoring call later than 60 minutes after the first, or after call 38;
  labels left go into the note, the bead stays in progress, 2 steps allowed".
- An "evidence kept beside the result" duty (program.md line 78, E0) is not a condition of a bar unless the text
  says so: decide at the PLAN, name it as a departure in STATUS, widen the existing gap bead (bd update --title +
  bd note) instead of a new one, and offer the human the other order in one sentence on the [human] line.
- Builder step while both placement lines wait at the suite's ceiling: the follow-up of the pool measurement
  (stored placements through `uv run python -m eval.e2e <input> <fixed.json> <placed> <workdir>`, row fields P0_ok,
  router, T0..T3, clean, flags, t3_kinds.by_type, T5_runtime_s), classes and a ROOM / NO ROOM / NOT DECIDED reading
  fixed in the bead; check with a 15-line python file that every board has its three input files before ordering.
- Refused Bash forms met here: jq through xargs; `ls <glob> | head -2; jq -s ... <glob>` in one call. A python
  file by Write passes on the first try. See [[plan-release-step-launch-and-releases-line]], [[plan-at-job-exit]].
