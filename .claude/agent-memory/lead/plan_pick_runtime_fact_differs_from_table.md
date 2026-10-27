---
name: plan-pick-runtime-fact-differs-from-table
description: Per-board pick gave a bad read; check err.log/log.json for which arm each board actually ran before ruling on the idea (E155: PSLab 162.8 at run time vs <=16 in table)
metadata:
  type: feedback
---
Before ruling a per-board pick (or any switch) experiment on its gate numbers, print which arm each board actually ran
(log.json key of the switch, err.log first line). E155: the gate failed (PSLab 137, 120ch 68) but the pick had sent both
target boards to Router v40 (run-time area_per_conn 162.8 vs <=16 in the step 1 table), so the plan never ran there.
Also: the builder harness (runs/e143/*) gives Router v40 PSLab 137-146 open (legalize deletes ~580, board_rules {})
against the Referee's 67, so gates set from Referee numbers are wrong there; use the same harness's plain arm.

**Why:** the stop lesson must name the failed part; "the plan failed" would have been false and closed a live idea.
**How to apply:** lesson = the part (pick vs plan), follow-up exp shares one fact function between check and router
and dry-prints the pick on all boards as step 1 (E159). Related: [[plan-split-budget-fails-pick-before-routing]].
