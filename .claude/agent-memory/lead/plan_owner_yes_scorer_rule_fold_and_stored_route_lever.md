---
name: plan-owner-yes-scorer-rule-fold-and-stored-route-lever
description: PLAN after the owner says yes to a scorer rule (pours) while a release is staged and a confirm job is pending: fold, defer the measure one step, lever on stored routes first
metadata:
  type: feedback
---
When the owner approves a scorer rule (e.g. router-added pours, 2026-10-21) while a release is staged (e11) and a confirm
run still has to launch: (1) Referee: the launch step runs alone (the measure task DEFERRED for that step; REVIEW
undefers it); (2) fold the rule into the staged release (one bump), with canaries + stored rows identical in every tier;
(3) time the bump request by when a measuring commit leaves the last 20 (count positions from git log), filed before the
confirm's last run ends; (4) builder: the lever goes FIRST as a post-pass on the Referee's stored routes of the current
best (no routing), with a lever-check close, then the opt-in switch; the screen waits for the bump.

**Why:** PLAN c20261021-204058-c1 (pcb-s3wl, nc4l, 9f4t): measuring was 3 of 20; doing the rule beside the r2 launch
would have put 2 tasks in 1 step (fails) and pushed the share over the cap.

**How to apply:** reorder an in_progress window task with `--status open` + `bd dep add <old> <new>` and set the new
one in_progress. Related: [[plan-two-owner-suite-changes-one-release]], [[plan-defer-launching-task-so-no-job-step-runs-beside]].
