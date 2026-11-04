---
name: plan_trainer_start_by_path_before_launch
description: gpu-run starts a script by file path; a router/learn trainer importing "from router.learn ..." dies (ModuleNotFoundError) → run `uv run python <path> --help` at PLAN before speccing any launch
metadata:
  type: feedback
---
Before writing a gpu-run launch bead, run `timeout 60 uv run python <router/...py> --help` from the repo root.
**Why:** 11-04 PLAN c065326: E344's trainer was smoke-tested by the builder as `python -m router.learn.e344_fanout`;
gpu-run only accepts `uv run python <script path>` (tools/gpu-run ~line 123), and by path sys.path[0] is router/learn,
so `from router.learn import ...` failed. A launch bead would have lost a step (fix = new code, gpu-run takes committed
code only). Caught at PLAN with one call; turned the bead into a prep step (path fix + smoke by path), launch next step.
**How to apply:** whenever a builder handoff says "launch next step", check the start-by-path line yourself; require
"smoke by path from the repo root" in every trainer/job spec's done-when. See [[plan_referee_slot_booked_use_builder_slot_launch_task]],
[[plan_launcher_in_scripts_refused_one_job_per_role]].
