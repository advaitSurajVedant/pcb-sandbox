---
name: plan-unexplained-gap-after-load-ruled-out
description: When a diagnose rules out machine load but a big same-router gap remains (E323: PSLab 27 vs 10 open), next diagnose compares today's code vs the scored launcher, not more labels
metadata:
  type: feedback
---
E323 ruled out load (CPU ratio <=1.31) yet E319's control arm left 10/12 open on PSLab/120ch vs scored 27/25 at the same wall. The scored worktree (wt/e14-v40-r2x) was already gone, and E319 kept no CPU log or open list, so the gap could not be read offline.

**Why:** a gap as big as E191's largest noise spread (14) may be a real code improvement nobody scored, or a launcher difference; both are worth more than another model.
**How to apply:** follow with a run that pits the builder's command against the scored suite's exact command on today's code, 2 reps each (E324). Every builder arm that may be compared with a scored run must keep cpu.json and the open list. Related: [[plan-oracle-list-from-other-run]].
