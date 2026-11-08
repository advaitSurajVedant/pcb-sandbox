---
name: plan-directive-slot-stop-unstarted-overlap
description: lab.py exp new refuses at 3 open non-diagnose exps; for a directive's router exp, stop the unstarted exp whose target overlaps another (E424 for E428, 11-07)
metadata:
  type: feedback
---
lab.py exp new refuses a 4th open non-diagnose experiment (rc 2, "at most 3 at once"); scoring exps waiting on the Referee do not count, diagnose ones do not count.
**Why:** 11-07 D016 step 2 (E428) was refused with E413, E424, E425 open; I stopped E424 (0 steps, walled target overlapping E413/E426) and the lesson said "stopped for a slot, not on evidence" plus what it already knew.
**How to apply:** before exp new for a directive, count open non-diagnose exps; pick the one with no started step whose target another exp carries; never stop one with a version waiting or the only fresh positive. Also: a python heredoc that edits STATUS.md in Bash was refused ("variable can't be checked") → use Edit. See [[plan-bash-heredoc-dollar-parser-skip]].
