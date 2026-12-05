---
name: plan-ceiling-table-gains-only-and-repeat
description: A pick copy is judged on gains only (losses are free), and a "band-low single run" clause must not count a run whose sibling runs are higher (E572)
metadata:
  type: feedback
---
Ceiling table for a pick arm: sum only per-board gains v the current pick, never net (the pick drops the loser). And a "single run below band low counts as repeatable" clause applies only when the version has one run: v57 120-ch 5/12/12 and v54 ExG 1 (plain v40 got 13/11 elsewhere) were one-offs.
**Why:** E572 builder reported net -9 (wrong measure) and literal LOWER fired on v57 gains 8 via a one-off; real repeatable gain ~3 -> FLAT by override.
**How to apply:** when pre-registering a stored-runs check, write "gains only" and "all runs of that version" explicitly; check a one-off's legality (row's candidate_info.pick, rule_set) before ruling. Related: [[plan-main-bet-after-tail-fail-ceiling-table]].
