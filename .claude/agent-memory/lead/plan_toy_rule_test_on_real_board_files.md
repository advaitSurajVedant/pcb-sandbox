---
name: plan-toy-rule-test-on-real-board-files
description: When a toy diag yields a general rule (E495 "FR keeps a movable wire unless a net needs its room"), test that rule on the real board's existing files in a 1-step no-job diag with a stop branch, not a bigger toy or a new core
metadata:
  type: feedback
---
E495 toy: chopped and long bus pieces both kept without conflict, both dropped when the crosser had no free layer. Builder's CALL "LAYER" was only the pre-registered label for "designer bus not all F.Cu" — an observation. I stopped E495 with a lesson from the table and opened E496 (budget 1): count other nets' final wires in our bus corridor per layer in the existing E492 O/P files, calls TAKEN-F / B-BLOCKED / NOT TAKEN, with NOT TAKEN = stop the line, no 4th guess.
**Why:** diag chains (E489-E495) kept narrowing without a stop rule; a toy's caveat (forced conflict) is answered by the real board's files, at no job cost.
**How to apply:** after a toy result, spec the real-board check from files already on disk, pre-register a stop branch, keep core decisions for the strategy step. Also: when a queued think hasn't run for several lead steps, say so in STATUS (driver matter), don't re-log it. See [[plan-diag-label-vs-report-toy-needs-crosser]].
