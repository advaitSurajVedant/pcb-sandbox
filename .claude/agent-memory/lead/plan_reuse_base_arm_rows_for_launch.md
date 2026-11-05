---
name: plan-reuse-base-arm-rows-for-launch
description: Builder wrote a two-arm launcher in scripts/ (refused by gpu-run, and moving it to router/ costs a step); the base arm already had rows from the parent exp, so launch only the new arm from committed code
metadata:
  type: feedback
---
When a builder hands over a job script that is not under router/ (gpu-run refuses it) or that re-runs a base arm,
check whether the base arm's rows already exist from the parent experiment with unchanged code (env flag default off).
If so, spec a one-line launch of only the new arm from the committed router/ entry point, env set on the command line
(gpu-run keeps the caller's env), and the read compares against the old rows.
**Why:** 11-04 18:50 PLAN, E364 step 2: scripts/e364_job34.sh ran SW1T + RESF; SW1T's 34 rows were in
runs/builder/e360/lay/rows.jsonl, and moving the script into router/ would only be launchable next step (committed code only).
**How to apply:** at PLAN, rg the launch path against gpu-run's router/*|eval/* rule; count base rows per arm before
speccing a re-run. See [[plan_launcher_in_scripts_refused_one_job_per_role]].
