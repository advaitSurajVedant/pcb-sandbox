---
name: plan-builder-follows-own-handoff-over-bead-notes
description: Builder ran the gpu-run launch lines from its own last handoff (exit 75, 18 s step) and ignored my foreground spec appended to the bead's notes (E228, 10-30 cycle 021436)
metadata:
  type: feedback
---
When the builder's own last handoff names commands (e.g. "NEXT STEP launches tools/gpu-run ..."), the builder runs those and skips lead notes appended to the in-progress bead. E228 step 3 was lost this way: slot held by E229's job, gpu-run refused twice, step ended in 18 s with nothing trained.

**Why:** the handoff is shown at session start; bead notes are read late or not at all. builder.md also says learning code starts with gpu-run, which backs the handoff over my note.

**How to apply:** when my plan contradicts the builder's handoff, close the old bead and create a NEW bead with the change in its description's first line ("DO NOT USE tools/gpu-run ... FOREGROUND"), and drop a 3-line lead note in comms/handoffs/builder/ (newest file = the one shown at start). Cite CLAUDE.md's "gpu-run for runs over 30 min" for short CPU training. Related: [[plan-train-step-slot-held-foreground-short-epochs]].
