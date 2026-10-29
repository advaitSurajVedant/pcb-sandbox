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
E181 (2026-10-27): same refusal (pcb-svfy), but the one extension was already spent on a double log, so the launch
took the last step (4/4) and the read would be step 5. Did: the launch step also writes a read script tested on an
equal-time baseline dir (E180's v40 arm); next PLAN the lead runs that one command (informational) and stops the exp
with the numbers; a GO goes to a new exp. Spec "code + launch in one step" never works: budget them as 2 steps.
E199 (2026-10-29, 3rd case): spec "add pool, then launch" in one task (pcb-qau6) → refused again, 3 h of slot lost,
and the builder filed a duplicate launch task. Spec any code change and its gpu-run launch as 2 tasks, the launch
task blocked by the code task (bd dep add), never one; close the builder's duplicate, keep one FIRST task.
Related: [[plan-train-code-uncommitted-launch-next-step-budget]], [[plan-duplicate-budget-correction-counts-as-extension]].
