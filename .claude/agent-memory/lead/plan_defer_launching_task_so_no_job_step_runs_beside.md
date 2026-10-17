---
name: plan-defer-launching-task-so-no-job-step-runs-beside
description: PLAN pattern (first tried c20261016-202749, not yet verified) — a builder task whose step launches a job defers itself after the launch so another line's no-routing step runs beside the job; claim order set by priority
metadata:
  type: feedback
---
When a builder task's next step only launches a gpu-run job (one job per role), tell it in a bead note to
`bd update <id> --status deferred` after the launch, naming the job id and "step N = read rows when the job ENDS".
Give the other line's next task a LOWER priority (P2 vs P1) and no dependency, and make its first step a
no-routing, no-job step, so it is claimed only after the launch and doesn't contend for the builder's CPUs.
When the job ends, PLAN/REVIEW sets the deferred task back to in_progress ([[review-undefer-needs-in-progress-and-held-request]])
and decides the order against the other in_progress task.
Also: a "provisional champion on a yes" step is a Referee task created behind the verdict task (bd dep), with a
"not applicable on no" close; pcb-3wlk's spec left the champion step to the lead.

**Why:** a dependency on the launching task would idle builder steps polling the job; poll-only steps also count
toward the line's plateau ([[review-poll-only-builder-step-counts-on-line]]).
**How to apply:** first used for pcb-auu0 (placement launch) + pcb-15lw (grouping model). At the next REVIEW,
check the builder claimed pcb-15lw only after auu0's launch; if the claim order went wrong, drop this pattern.
Variant (PLAN c20261016-205456, unverified): a launch-only step is ~4 turns, so a bead note puts the other line's
no-job PART 1 in the SAME builder step (claim it after the defer; stop by 45 turns). Ledger: the launch step is
granted (not counted) and the step counts once, for the other line. At REVIEW check both parts landed under 60 turns.
