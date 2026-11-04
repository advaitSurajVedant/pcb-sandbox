---
name: plan-job-script-env-vs-spec
description: E331 job copied E328's launch and popped PCB_E190 although the spec said pass on; grid + full ran pass-off, pick did not hold (PSLab 23/23 vs pass-on 10)
metadata:
  type: feedback
---
Before reading any job's numbers against a "pass on" (or any env-setting) baseline, rg the job script for the env line
(`rg -n 'E190' router/<exp>_job.py`) and the run's log.json for the block the setting writes (`"e190"`).

**Why:** E331 (11-03) copied E328's "variant A" launch, which does `env.pop("PCB_E190")`; the spec said v57 = pass on.
All 16 quarter runs and both full runs were pass-off; the quarter pick (cost 100, +5.5 vs spread 4) gave 23/23 open at
full time, level with pass-off default (19/31), while pass-on default leaves 10. Same family as the E324 champion launch
lacking PCB_E190 ([[plan-champion-launch-missing-pass]]).

**How to apply:** every job spec that relies on a setting says "prove it: log.json holds <block>" in the 120 s check;
at PLAN, when a job's result arrives, check the env line before judging. A run with the setting wrong gets a budget +1
rerun with the setting right, not a stop.
