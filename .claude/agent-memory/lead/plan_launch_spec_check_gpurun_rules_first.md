---
name: plan-launch-spec-check-gpurun-rules-first
description: Launch spec with env/taskset prefix + scripts/ path + uncommitted launcher was refused by gpu-run (E185 pcb-b6hr), though env_facts already said taskset is refused
metadata:
  type: feedback
---
Before writing any `tools/gpu-run` command into a spec, check env_facts_for_planning.md (line ~82): gpu-run refuses
env-var and taskset prefixes, scripts outside router/ or eval/, and router/ files not committed at HEAD. Pin cores
inside the script (os.sched_setaffinity); launch through a committed router/ launcher; if the builder writes the
launcher in the same step, the launch moves to the next step (the driver commits between steps).

**Why:** E185 (10-27/28) lost a whole builder step and needed its one budget extension: my spec said
`E185_PIN=1 tools/gpu-run e185data taskset -c ... uv run python scripts/e185_viacost.py`, all three refused.

**How to apply:** every launch spec: bare `tools/gpu-run <name> uv run python router/.../<committed>.py ...`;
git log the file first. Related: [[plan-spec-bare-launch-lost-args-give-full-command]].
