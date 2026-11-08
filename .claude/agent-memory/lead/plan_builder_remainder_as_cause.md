---
name: plan-builder-remainder-as-cause
description: Builder handoff named a cause (plan trimming, 88%) that was only a remainder in its JSON, and cited a report file that did not exist (E438 s1)
metadata:
  type: feedback
---
A builder handoff's cause attribution can be a subtraction, not a measurement: E438 s1 said "88% never planned = plan maker trimming", but s1.json only had lay_failed minus planned_then_lost; "never in plan" could be trimmed by trunk_fix.extract or never laid. It also cited runs/builder/e438/s1.md, which did not exist.

**Why:** planning a fix (keep-all plan) on an unmeasured cause wastes a cap slot.
**How to apply:** at PLAN, open the cited file; if the cause is a remainder, spec a split step (buckets summing to the total within 5%) and put "report file exists" in done-when. Also: a bead left `blocked` after its job finished never shows in bd ready — reopen it (pcb-y1zbq). See [[plan-null-row-field-check-work-files]].
