---
name: plan-full-run-blocked-register-referee-scores
description: Builder's pre-registration full-board check can't run (1 builder gpu slot held, foreground cap 10 min < board budget) → register now, Referee's screen in its own slot is the full run; move pre-rule into the score task
metadata:
  type: feedback
---
When a fix's builder-side full-board trial is blocked (E169 v41 on ExG/P8000/wavegen: builder's one gpu-run slot held by E161 for ~1.5 h; Bash foreground max 600 s but ExG's e13 budget is 1149 s), do not defer it behind the running job. Respec the builder task to "register the version only" and let the Referee score it on the full suite in the Referee's own free slot.

**Why:** the trial boards are a subset of the Referee's suite; waiting would push the fix behind the learn exp's 5 h data run on the same builder slot. The fix touches only 7/56 boards, so a bad version costs only one idle Referee slot.

**How to apply:** check `tools/gpu-run --status` and the board budget against the 10 min foreground cap before speccing a builder "full run" step. If blocked, copy the trial's pre-rule (no-regression board stays clean, target better, control no worse) into the Referee score task's notes and set it p0. See [[plan-fix-go-add-most-touched-clean-board]], [[plan-gpu-run-one-job-per-role-queue]].
