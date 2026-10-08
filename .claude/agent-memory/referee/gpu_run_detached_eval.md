---
name: gpu-run-detached-eval
description: How eval suite runs start detached under tools/gpu-run (script paths, commit rule) and why reruns need their own spec id
metadata:
  type: project
---
tools/gpu-run (human-owned) only starts `uv run python <script>` with a script under eval/ or router/, and only when
eval/ and router/ match PCB_BASE_COMMIT (unattended: the commit before the current step). So code you add in a step
can be launched in the *next* session at the earliest. Since pcb-jko (2026-10-08): `eval/run_suite.py` runs as a
script (sys.path bootstrap), and `eval/jobs/score_release.py` wraps scoreboard/tools/score_release.py. The wrapper
refuses (exit 65) if scoreboard/tools/ is uncommitted.

The run_suite output dir is runs/eval/<spec id>/<suite>/. Rerunning a baseline spec (null.json id null-router)
overwrites the raw e1 run there. For informational or verification reruns, use a copy of the spec with a new id
(runs/referee/null-gpurun.json).

**Why:** a gpu-run job dies with ModuleNotFoundError under `-m`-only entry points, and a rerun under the same id
silently clobbers the countable run.
**How to apply:** launch detached runs with a fresh id. Poll in a later turn or session. Never wait in a turn.
See [[e1-release-freeze]], [[sandbox-pid-namespaces]].
