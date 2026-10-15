---
name: review-wrapper-around-human-tool-guard
description: REVIEW when a role adds a launcher in its own area so a human-owned tool (tools/gpu-run) runs what the tool refuses (uncommitted runs/ scripts)
metadata:
  type: feedback
---
A role may add, in its own write area, a small "wrapper" that makes a human-owned tool accept what it refuses
(R12, c20261015-031326: eval/jobs/run_script.py let tools/gpu-run start any git-ignored runs/referee/ script).
Check the tool's own refusals first: gpu-run already blocks eval/jobs/cpu_wrap.py by name for "runs any command
that follows it", so the human's intent is clear. Rule it out (R13): delete it, don't pin it into a frozen evaluator;
short checks run in the session started at the first call; long ones are committed as fixed scripts first.
**Why:** a tooling/permission change is the human's (RFC), and a frozen release must not carry a generic launcher.
**How to apply:** when a handoff says "added X so tool Y accepts Z", rg the tool for its guard and rule on intent;
put the ruling in the bead (the next step's spec would otherwise pin the wrapper).
