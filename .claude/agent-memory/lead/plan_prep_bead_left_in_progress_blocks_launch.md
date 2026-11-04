---
name: plan-prep-bead-left-in-progress-blocks-launch
description: Split write/launch beads: builder left the write bead in_progress after finishing it (E331 pcb-vzoh5, 11-03), so the launch bead stayed blocked; close it at PLAN if its handoff meets done-when
metadata:
  type: feedback
---
When a write bead and a launch bead are split (gpu-run takes committed code only), the builder may finish the write bead
but leave it in_progress ("still in progress" in its handoff). Then `bd ready` shows nothing new and the builder
resumes the write bead instead of launching.

**Why:** E331/E329 combined job, 11-03: pcb-vzoh5 done (job written, 120 s check ok, committed 18d5863e) but left
in_progress; pcb-wyafe (launch) depended on it.

**How to apply:** at PLAN, `bd show <launch bead>`; if its prep is in_progress and the prep's handoff meets done-when,
`bd close <prep> -r "<evidence>"` and check `bd ready -l role:builder`. Related: [[plan-bd-deps-blocks-direction]].
