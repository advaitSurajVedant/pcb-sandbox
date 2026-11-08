---
name: plan-slot-busy-use-step-for-control-arm
description: When the launch step is blocked because another experiment's job holds the builder's one gpu-run slot, spend the step on no-job pre-checks that make the run decisive (same-job control arm, crosser table, check the metric's snapshot exists)
metadata:
  type: feedback
---
Launch blocked by another job in the builder slot → make that step a no-job prep: add a same-job control arm for the known failure mode, a per-unit prediction table, and confirm the check's measurement (e.g. pass-1 snapshot) is actually written; extend budget +1 once.

**Why:** 11-08 E465 s2 GO while E464's job held the slot till ~15:15; E458 had shown fixed lanes block crossers and E454 showed stage snapshots may all be post-Freerouting, so a bare launch could have produced an unreadable or "no gain" run.

**How to apply:** at PLAN, check `tools/gpu-run --status` before writing a launch bead; title the prep bead "Do now (no job)"; launch goes next step as a bare command. See [[plan-launcher-edit-one-step-before-launch]], [[plan-stage-snapshots-start-after-fr]].
