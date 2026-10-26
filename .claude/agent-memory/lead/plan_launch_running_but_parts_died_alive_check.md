---
name: plan-launch-running-but-parts-died-alive-check
description: gpu-run job shows "running" while every child run died at 0 s (launcher's subprocess python3 under uv run = venv without pcbnew); launch Done when needs a 2nd status + child logs check
metadata:
  type: feedback
---
A launch task can "pass" (gpu-run --status says running) while all child runs exit 1 at once: E127 e127-s1 (10-26) ran
`python3` from a launcher started with `uv run`, which resolves to the venv Python with no pcbnew.

**Why:** the job wrapper stays alive (heartbeat) even when its children die, so "status running" alone proves nothing;
it cost one cycle (launch -> builder found it dead -> fix -> commit -> relaunch).

**How to apply:** in any launch task's Done when, ask for (1) `/usr/bin/python3 -c 'import pcbnew'` before launch when
children need KiCad, (2) a second `gpu-run --status` at least 60 s later, (3) the child logs free of exit 1 /
ModuleNotFoundError. Related: [[plan-train-code-uncommitted-launch-next-step-budget]].
