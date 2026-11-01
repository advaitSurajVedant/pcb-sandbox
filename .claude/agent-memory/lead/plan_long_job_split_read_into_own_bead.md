---
name: plan-long-job-split-read-into-own-bead
description: When a builder step launches a job over 30 min, close the launch bead and put the read in its own blocked bead, with another no-routing bead at higher priority to fill the wait (E308 2026-10-31)
metadata:
  type: feedback
---
A step that launches a long job (E308 karabas ~3674 s) should close its bead at step end; the result read is a separate bead that depends on it, at lower priority than a no-routing bead (E307 P0) that fills the wait.

**Why:** a builder resumes its in-progress bead first and quits when that bead waits on a running job (E297 3x, see [[plan-slot-held-no-routing-step-first]]).

**How to apply:** check the launcher's runtime at PLAN (`rg -n` the launcher for its per-board seconds); over 30 min means tools/gpu-run. Then: launch bead says "close this bead", read bead `bd dep add <read> <launch>`, filler bead at P0.
