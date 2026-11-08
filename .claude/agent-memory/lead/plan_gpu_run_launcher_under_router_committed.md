---
name: plan-gpu-run-launcher-under-router-committed
description: gpu-run refuses launchers outside router/ or eval/ and uncommitted router/ changes; a script dry-run doesn't test that (E465 s4 lost 2026-11-08)
metadata:
  type: feedback
---
gpu-run only launches scripts under router/ or eval/, and refuses if router/ has uncommitted changes at launch.
E465 s4 lost its launch: launcher was written to scripts/ and dry-run as a plain python script, which passed.

**Why:** the "write + dry-run step N, launch step N+1" rule ([[plan-launcher-edit-one-step-before-launch]]) tested the
script, not the launcher tool's acceptance checks; the step was the exp's budget extension, so the read fell to the lead.

**How to apply:** in any prep-step bead, say "write the launcher under router/ (or eval/)"; in the launch bead, "no
router/ edits this step, launch first, then other work". If a launch fails and budget is spent, make the launch the last
step and read rows yourself at the next PLAN (no second extension).
