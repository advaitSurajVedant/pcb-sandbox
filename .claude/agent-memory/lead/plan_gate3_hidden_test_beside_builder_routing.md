---
name: plan-gate3-hidden-test-beside-builder-routing
description: PLAN that orders a placement line's gate 3 hidden test (h1 path, plumbing never run) in the same cycle as a builder's routed human-placement measurement on pool boards - what to read, what PASSED means, bead order
metadata:
  type: feedback
---

Ordering the first hidden test on the placement path (eval/holdout_place.py, release h1) together with a builder
foreground routing step: create the Referee's launch bead FIRST (its id goes into the builder's guard), then the
builder's bead, then put the builder's id into the launch bead with `bd update <id> --body-file <spec file>`.

**Why:** PLAN c20261011-133823 (about $1.9 of $4, 21 calls). Two facts changed both specs and neither was in my
notes: (1) eval.e2e score() does not route when P0 fails (eval/e2e.py line 232), so "route the human references
through eval.e2e" covered only 7 of the 22 open pool boards; the other 15 need e2e's route() (line 187) plus the
scorer's metrics call, labelled as their own count. (2) tools/holdout says "a run that errors doesn't count", but a
placer that cannot start inside the no-network sandbox gives void candidate rows and a counted "no", and the h1
request itself says the 3 plumbing boards may all be filtered ("no board kept").

**How to apply:**
- Count the comparison side's reach before the spec: a small script over the builder's boards.tsv and each board's
  row.json ref_p0 (runs/lead/plan-133823/refp0.py), not the builder's "8 of 31" sentence.
- Launch bead: PASSED for plumbing = a valid verdict line AND boards 1 or more AND the candidate's placer ran on a
  kept board scored on both sides; anything else = no launch, a request for plumbing boards, bead stays in progress.
  Command form: tools/holdout plumbing|run <name> --need better python3 eval/holdout_place.py --candidate
  router/candidates/<line>.json@<commit> --reference grid. Gate 3 asks "better", a promotion "not worse".
- Leave champions.json to the PLAN that reads the answer (a placement champion changes joint-search's bar).
- Guard item worth a line: which tree the candidate's code runs from (the commit's or HEAD's) when the line's later
  version added a default-off flag.
- Builder's wave order when sides differ in worth: one route of every board first, second draws last; no new wave
  after minute 55; its item 0 reads the launch bead's notes (HIDDEN TEST LAUNCHED / ANSWERED) before any route.
- Tell the human in Next what the request estimated for the run (about 9 boards, not program.md's 40).
- See [[hidden-test-planning]], [[plan-nothing-changed-builder-routes-before-launch]],
  [[plan-suite-request-after-pool-reading]].
