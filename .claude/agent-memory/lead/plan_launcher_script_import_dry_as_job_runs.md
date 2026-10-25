---
name: plan-launcher-script-import-dry-as-job-runs
description: New router/<x>_launch.py run by gpu-run as a script crashed on "No module named router" (E105) though its dry passed; spec the dry to run the exact gpu-run command form
metadata:
  type: feedback
---
A new launcher under router/ that does `from router import ...` fails when gpu-run runs it as `uv run python router/x.py`
(the repo root is not on sys.path): E105's first launch died in seconds, costing a cycle (fix + driver commit + relaunch).
**Why:** the step-1 dry imported the module from tests or another entry, not the exact job command.
**How to apply:** in a code-step spec with a launcher, Done when includes "dry runs the launcher with the same command
gpu-run will use (`uv run python router/<x>.py dry` or similar), from the repo root". When a launch crashes on import,
check `git status router/` is clean before the relaunch task: then chain the read task behind the relaunch (bd dep add)
and push its defer to relaunch time + job length. See [[plan-launch-script-uncommitted-extend-and-gate-read]].
