---
name: plan_launcher_in_scripts_refused_one_job_per_role
description: Builder handoff gave a gpu-run launch of scripts/e311_launch.py; gpu-run refuses scripts/ and allows one job per role → rg tools/gpu-run before speccing any launch; two experiments' runs = one combined router/ job
metadata:
  type: feedback
---
Before speccing a launch bead, check the launch line against tools/gpu-run: only committed Python under router/ or
eval/ (line ~134), and ONE job per role (line ~145; MAX_JOBS=2 is the global cap, not per role).
**Why:** 11-01 00:32 PLAN, E311's handoff said "launch first thing: tools/gpu-run e311-big uv run python
scripts/e311_launch.py"; I first specced it and even wrote "2 builder jobs may run" from the accepted 10-26 RFC and
MAX_JOBS — both wrong (memory plan_accepted_rfc_check_tool_before_spec already said so). A 2 h E311 job would also have
blocked the main bet's karabas run.
**How to apply:** rg -n "router/\*|running_jobs \"\$role\"" tools/gpu-run at PLAN; when two experiments both need a run,
spec ONE router/ job that runs both side by side (split workers), main bet first in line. See
[[plan_multi_arm_long_runs_one_job_launcher]], [[plan_slot_held_chain_two_jobs]].
