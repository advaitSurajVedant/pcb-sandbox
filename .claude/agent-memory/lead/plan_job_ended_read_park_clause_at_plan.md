---
name: plan-job-ended-read-park-clause-at-plan
description: When a deferred line's job has ENDED by PLAN time and its park clause is pre-set, the lead reads the clause (lever log line + clean count) itself and parks at PLAN, saving the builder read step
metadata:
  type: feedback
---
If a deferred task's fast-loop job has ENDED when PLAN starts and the line's park clause was set in advance
(e.g. "0 of N targets clean, or a target log without the switch's line"), read it yourself at PLAN: the job's
out.log rows (`tools/gpu-run --status <id>`, run alone) for clean counts, and `rg -n "<switch line>"` in the
work folders' candidate.log for the lever. If met, close the task with the numbers, park the line with a
post-mortem, make the exploring line active, and move leftover chores (script hardening) into the next line's
build step that edits the same file.

**Why:** fr-time600 step 8 (2026-10-20 PLAN c20261020-174018-c1) was a pure read; doing it at PLAN gave the
builder step to fr-v250 at once. See [[review-check-credited-stage-ran-and-bg-loop-mtime]].

**How to apply:** only when the clause is mechanical; if any target cleaned, leave the read (table + fast-loop
rule) to the builder. 2nd use: fr-v250 (PLAN c20261020-181053-c1): a version-swap lever has no log "line" of
its own; check the tool's banner instead (`rg -l "Freerouting 2.5.0" -g freerouting_0.log` = 13 of 13). If it
was the last open line and the human question is already asked: park + WAITING FOR OWNER, no new task.
3rd case (tidy-small step 8, PLAN c20261022-035037-c1): run.log showed the gate acting on targets (fewer vias
kept on 6 of 11), so NOT mechanical: undefer + in_progress for the builder's read, and rewrite the next line's
task if its WHEN says "only while job X runs" (pcb-f1t0 would have been blocked forever).
