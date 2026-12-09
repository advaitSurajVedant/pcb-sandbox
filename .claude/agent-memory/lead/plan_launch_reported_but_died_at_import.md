---
name: plan-launch-reported-but-died-at-import
description: E604 job "launched 04:16" in builder handoff and STATUS but exit 1 at import in 1 s (bare script, no sys.path); also placement reach spent after E601 (9 of 10 unclean fail on designer layout) and job-row causes don't sum to opens
metadata:
  type: project
---
E604 (12-09): the builder handoff and my STATUS line to the owner said the job launched; `tools/gpu-run --status`
showed exit 1, ModuleNotFoundError 'router' (bare `python router/x.py`, gpu-run rejects `-m`). 0 rows, a correction
to the owner, 30 min of idle machine found only because I polled.

**Why:** a launch bead ended on "launched" without a status check; I copied it to the owner unverified.
**How to apply:** every PLAN, poll `tools/gpu-run --status <id>` before writing "running" anywhere; launch beads
say: sys.path insert as router/e601_fallback_launch.py:16-19, a --dry run exit 0, status + first log 60 s after
launch, "exit under a minute = failed launch, fix in the same step". Jobs write their own table so an
over-budget experiment needs no table step.

Also 12-09: after E601 GAIN only the amplifier is designer-0 among the 10 unclean e2e boards (E580 table) →
placement reach spent; rows.jsonl "causes" do not sum to opens (LED 10 v 35) → E606 per-connection table before
any router bet; don't group boards from October leads (stm32 0.2 mm class screen ≠ neck; E582 neck failed).
`exp new` refused x2 for the place exp while the diagnose one passed → [human], retry once next PLAN.
Related: [[plan-prelaunch-checks-skipped]], [[plan-designer-ceiling-before-spot-job]], [[plan-lab-permission-partial]].
