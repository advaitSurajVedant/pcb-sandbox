---
name: review-open-connection-table
description: REVIEW of a builder's cause table for incomplete placed boards; the stored human-placement run is the control (one jq of rows, six router logs); what a diagnosis spec must ask next time
metadata:
  type: feedback
---

Rule: a table that classifies open connections under a placer's placement is read against the same boards in the stored human-placement run before any class is called a cause. The PLAN's spec should ask for that control as columns; if it did not, the REVIEW makes the read itself.

**Why:** at REVIEW c20261010-191749 the table (pcb-cn0, 23 rows on 7 place-v1 boards) had three classes that changed meaning beside the control. (1) "Freerouting complete, then legalize deleted 29 / 84 items" looked like a router-side cause; the human placement of the same two boards lost 34 / 83 items at the same stage and ended complete. (2) The "pad gap under the need" class rested on .547 mm against .55 on 3 of 4 rows. (3) Class order (gap classes before the budget classes) hid that all 14 motor rows were budget-bound: the pin routes the human placement of motor in 36 s and spends 258 s on the placer's. My spec had asked for pad gaps against the human placement, not for the human run's router fields.

**How to apply:**
- Control run: runs/eval/place-v1-reference-v21-e6/place-v1/rows.jsonl (source "reference", draft scorer, one run: informational). One jq over it and the candidate's rows with `select(.board|test("^(a|b|c)"))`: `.tiers.T2_legal_completion`, `.router.wall_s`. Then `.legalize` and `.fr_final` from router.log of each board in both runs (explicit paths, no glob).
- For a threshold class, read the margin in the table's own columns before repeating the count.
- For classes with precedence, count the lower class's condition over all rows too.
- A diagnosis spec for a placed suite names, per board, the control run's wall time, T2 and stage counts as columns, and says which run that is.
- Place runs: meta.json has no scorer or pin fields (they are in each row: `.scorer`, `.evaluator`, `.inner_router.commit`); a P0-fail row has no `.router` and no `.tiers`: write `if .P0_ok then ... else 0 end`.
- Run-to-run on the same placement comes free with the suite's A/A runs: pair them per board (`group_by(.board) | map(select(length==2))`) and say which open connections of the candidate are no larger than that difference.
- `uptime` in the first call caught a load burst (54 to 59 for about 3 min, no cycle routing): three readings, `find -newermt` since the last commit, CPU pressure, name no cause. See [[review-noise-floor-step]], [[review-release-request]].
- A [measure] builder step the PLAN gave no line counts on no line; say so in a History bullet.
