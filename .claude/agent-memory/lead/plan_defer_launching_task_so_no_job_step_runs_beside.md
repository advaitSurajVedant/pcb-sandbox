---
name: plan-defer-launching-task-so-no-job-step-runs-beside
description: PLAN pattern (defer verified c20261016-205456; same-step second task FAILED) — a builder task whose step launches a job defers itself after the launch so another line's no-routing step runs beside the job; claim order set by priority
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
Variant FAILED (PLAN c20261016-205456 -> REVIEW same cycle): a bead note put the other line's no-job PART 1 in the
SAME builder step after the launch+defer; the builder launched, deferred and STOPPED (6 turns, 13 s), never claimed
the second bead. Don't plan two tasks in one builder step; a launch step is a whole step. The defer itself worked:
the other bead became the only ready one, so the NEXT step claims it. Ledger: launch-only step granted, other line 0.
Split variant (PLAN c20261020-172400-c1): when the other line's task is "smoke + its own job", split the no-job smoke
into its own bead (P1 vs the launcher's P0, `--deps blocks:<job bead>`), so it fills the step beside the job; the job
bead stays blocked by the launcher too. Check at REVIEW that pcb-b90l ran the step after pcb-utbh's launch.
Referee variant (PLAN c20261021-151440-c1): the Referee launched its e10 bar job but left pcb-u6kj in_progress, so its
next steps would only poll; the lead deferred it and set the ready measure bead (pcb-nc4l) in_progress. Also check that
the measure bead's code lands outside eval/ while a release tree guard (eN_tree_rule) gates the next launch. Check at REVIEW.
Also used with NO other line (REVIEW c20261020-165022, pcb-e8ir step B): defer after launch so the driver's job-wait runs instead of poll-only builder steps that each count on the line; the lead undefers + in_progress when the job ENDS.
