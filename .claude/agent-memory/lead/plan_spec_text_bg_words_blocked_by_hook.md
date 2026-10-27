---
name: plan-spec-text-bg-words-blocked-by-hook
description: A bd create spec that says "run_in_background" or "nohup &" is blocked by the no_bg_runs hook even though it only describes the run; write "one foreground script, a pool of N" instead
metadata:
  type: feedback
---
The no_bg_runs PreToolUse hook scans the whole Bash command text, so a task spec (bd create -d "...") that mentions
run_in_background or "nohup &" is refused as if it started a background run (E168 task, 2026-10-27).

**Why:** the hook can't tell spec text from a command; one refused call costs a turn and the chained directive update with it.
**How to apply:** for parallel short runs in a builder step, write "run the N runs side by side from one foreground
script (a pool of N processes, about M min)"; for longer runs, "tools/gpu-run". Keep directive updates and bd create in
separate calls so one refusal doesn't drop the other. Related: [[plan-gpu-run-one-job-per-role-queue]].
