---
name: plan-launch-refused-uncommitted-extend-once-precount-data
description: PLAN when the builder's launch was refused (code uncommitted until the driver's end-of-step commit) and the exp's step count is near budget; plus a cheap lead pre-count of a learn exp's data gate
metadata:
  type: feedback
---
E140 (2026-10-26): builder wrote the launcher, gpu-run refused (router/ uncommitted), step logged; the driver commits
after the step, so next step the launch works. Steps were 3/4 with no run yet (s1 logged twice).
Rule: `git status --short router/` empty + `gpu-run --status <last builder job>` finished → slot free; extend once
(`lab.py exp budget E<n> --add 2 --why`) to cover launch + read + any pre-ruled extra step, so no 2nd extension is needed.
Append the launch Done when (2nd status ≥60 s, child log pcbnew) to the open launch task, don't make a new one.

Learn exp data gate: autopsy JSONs keep opens in field `list` (class, blockers, net, a, b, length); `classes` has counts.
A 20-line python count over runs/autopsy/*/*/*.json answers "≥8 boards?" before the builder starts (18 boards on 10-26).
**Why:** saves a builder step that might stop on the gate; tells the builder field names.
**How to apply:** when a learn exp's s1 has a pre-ruled data gate, pre-count it in PLAN and note it on the task.
Related: [[plan-train-code-uncommitted-launch-next-step-budget]].
