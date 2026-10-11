---
name: plan-two-foreground-routing-steps
description: PLAN that must order a builder table and a Referee scoring run that both route; how to size foreground calls from the script's own limits; place_suite and p1 facts for a spec
metadata:
  type: feedback
---

When the builder and the Referee both have routing to do, put both in the foreground of the SAME cycle: steps are
sequential (builder, then referee), so nothing overlaps, and no job is needed if each fits a step. A job launched
by the Referee would run beside the next cycle's builder step instead.

**Why:** PLAN c20261010-182136: the builder's 9-board table (0 rows after a cut background run, see
[[review-cut-background-table]]) and placement-v4's gate 2 run both waited; a place-v1 run of placer output is
only about 10 to 15 min of wall (the reference run: 1048 router seconds over 35 boards at --jobs 4).

**How to apply:**
- Size each call from the script's own kill limits, not from the spec's hopes: Read the `sh(cmd, limit)` calls
  (place_search_table.py: 400 s per search, 900 s per e2e side). One wave per call: boards per call = --jobs.
  Two things in sequence that each write their result when done (the two e2e sides) may share a call: a cut call
  repeated does only the missing side.
- A step ends at 90 min (tools/cycle.py --timeout-min; max turns builder 60, referee 80, lead 60): write a "no
  routing call after minute 55" rule into a spec with many routing calls.
- eval.place_suite skips a board that has a row (resume): a re-run of an error row needs another run id (-rr).
  Rows carry `scorer`; p1 rows are never compared with the stored e6-draft runs (PROTOCOL section 11), so a spec
  names no comparison column until a p1 reference run exists. The p1 record (tree commit, empty git status of
  eval/) is item 0 of every place-v1 scoring spec.
- First call of a PLAN: `uptime`. A burst (load 35, no role routing) stood at this PLAN's start; three readings,
  a find -newermt over runs/, the last lines of ~/.cache/graphify-rebuild.log (no timestamps in it), name no
  cause, and ask a load reading before each routing call in both specs.
- `cd X; jq ... relative/path` is refused: absolute paths, as [[env-facts-for-planning]] says.
