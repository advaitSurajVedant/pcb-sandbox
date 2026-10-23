---
name: review-stop-rule-gained-board-can-turn-flipper
description: REVIEW: a re-bar stop rule's "more bar runs only shrink the bar" is false under the flipper rule; stop early only if the gained board is impossible for the bar version
metadata:
  type: feedback
---
A stop rule on a re-bar job ("remaining runs can only shrink the bar set, so they can't change the word") misses the
Referee's flipper rule: "gained" = clean in every candidate run AND in NO bar run, so one more bar run that cleans the
gained board turns it into a flipper and the gain is gone. Before stopping early (or before writing such a rule), check that
each gained board cannot be cleaned by the bar version, e.g. it needs a feature the bar version lacks (v40's mppt gain needs
the power pour; v37 left 1 open in all 3 e10 runs). If that holds, a partial run is enough: amend the bead's stop rule to
"trigger row seen" instead of "run has all rows" and set the task in_progress.

**Why:** d5az (10-22 18:34): v37's re-bar run 4 lost Horticulture at row 8 of 56. Under the old rule it would wait about 1.7 h
for the rest of the run. My original reasoning ignored flippers.

**How to apply:** at any pending stop rule, read the confirm report's "Gained (n):" line and the bar version's rows for
those boards. Related: [[plan-futile-confirm-holds-slot-no-job-stop]], [[review-lucky-bar-board-spread-rebar-question]].
