---
name: plan-prerule-control-side-effects-and-launch-in-next-task
description: PLAN that reopens a scorer step after a ruling: pre-rule the control's expected side effects of the new rule (zone refill vs required lists from stored fills); a routed run of code written in a block's last step launches as the NEXT task's first call
metadata:
  type: feedback
---
PLAN c20261014-225952 (~$1.7, 30 calls). My REVIEW ruling R2 (scorer refills zones before every check) met an older
fact: the required-connection lists were built from the designers' STORED fills (Risk: a refill changes 10 boards'
lists). The control step 2b-0b demanded "connectivity 1 on 91 of 91", which the refill could break on those boards and
stop the release for an expected reason. I pre-ruled in the bead note: lists stay frozen (program.md: "required when
the designer's routed board makes it ... with a filled zone"); zone-only joins that read open after refill = class
Z-refill, reported, not a control failure; any track/via open join still fails it.

**Why:** a ruling that changes how the scorer reads boards has side effects on every frozen artefact built the old
way; a control written before the ruling then fails on an expected case and costs a Referee step plus a ruling.
**How to apply:** when reopening a scorer task after a ruling, list the frozen artefacts made before it (rule sets,
designer lists, required lists, canaries) and for each say in the note whether it is redone or kept, and what the
control may show because of it.

Second lesson: tools/gpu-run runs only code committed before the step (PCB_BASE_COMMIT, lines 82-86). A block's last
step that writes new code can't route it. Spec: commit a launcher + a "LAUNCH:" note, keep the task in progress; the
next PLAN defers it and puts the launch as the first call of the next task (other line); the next block of the line
reads the batch. Related: [[plan-rescope-method-to-routable-form-and-routes-outlast-steps]].
