---
name: plan-two-runs-arm-refused-stale-worktree
description: two_runs.py job silently ran one arm when aa_runs refused the other (stale runs/wt/<name> from a stopped job); and runs/suites/<suite> in a Referee worktree is built at run time, so a lookup there is valid
metadata:
  type: feedback
---
After a Referee job is stopped, its worktree runs/wt/<name> stays; relaunching the same plan name in two_runs.py makes aa_runs print `"problems": ["runs/wt/<name> exists"]` in out.log and run only the other arm (E189 v54, 10-28: v40 r2 refused, v54 alone).

Also: runs/suites/<suite>/<board>/ (with input.designer.json, rules) is NOT in main's runs/suites but is written inside the Referee worktree by the harness at run start; I nearly called v54 void before ls-ing the worktree a minute later.

Repeated: the E161 v40 r2 arm was refused in BOTH two_runs jobs (e14-v40r2-v53r1 and e14-v40r2-v54r1) although the second spec said "move it to quarantine first": it was never checked. Since 10-28 specs also require `tools/gpu-run --status` after 60 s showing no "problems" line, as part of Done.

Also: a deferred Referee task (19:30Z) can be undeferred early — `tools/gpu-run --status <job>` at PLAN showed the job finished 18:18Z (10-28), saving an hour.

**Why:** a missing arm changes the comparison (no side-by-side control, no bar run); a false void call wastes a builder step and a scoring slot.
**How to apply:** each PLAN with a fresh Referee job, read out.log for "problems"; relaunch specs say "move stale runs/wt/<name> to runs/quarantine/ first". Before ruling a path lookup void, ls the Referee worktree after its job started. Python one-liners need approval in lead sessions: use ls/rg. Related: [[plan-harness-tested-in-builder-folder-fails-in-referee-s0]]
