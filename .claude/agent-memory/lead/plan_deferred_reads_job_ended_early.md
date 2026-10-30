---
name: plan-deferred-reads-job-ended-early
description: Read/launch beads deferred to a predicted job end sat idle when the job ended early (e229d done 03:58 vs 04:15-04:40 predicted; e228use done ~04:25 vs 05:20 predicted, 2nd time); also lab.py exp new prints only the similar list on success
metadata:
  type: feedback
---
At every PLAN, run `tools/gpu-run --status <job>` for each job a deferred bead waits on; if it finished, `bd update <id> --defer ""` (or `bd undefer <id>`; it works) so the builder isn't left with nothing to do (E229 10-30: all 3 builder beads were deferred, the job had already finished).
**Why:** defer times come from a guess at when the route ends; routes often end early, and an empty `bd ready` wastes a builder step.
**How to apply:** when a quick launch and a main-bet read both become ready together, put the launch in the read bead's description line 1 as a 4-call step start, and set the launch bead to p1 so the main-bet bead gets claimed. Also: `lab.py exp new` with --why-new can print only the "similar" list on success; run `lab.py exp list` before retrying (a retry hits the 3-experiment cap). Related: [[plan-job-task-in-progress-blocks-main-bet-dep]]

Also (E228 10-30): an offline hit rate (PSLab 2/14 spots within 1 mm) did not predict the route use (PSLab via opens 14 -> 3, total 27 -> 12, better than designer spots 19); judge a via-spot model by the route arm against random and designer arms, not only the offline metric.
