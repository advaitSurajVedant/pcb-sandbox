---
name: plan-score-bead-gate-by-dep-not-text
description: A score bead whose spec says "start after job X ends" went ready once its builder dep closed (v71 pcb-nigxm, 11-14) — gate it with a bd dep on the running job's referee bead
metadata:
  type: feedback
---
A Referee score bead whose text says "start after job X ends" goes ready as soon as its other deps close, and the Referee may launch beside the running job (load confounds the clock, E511).

**Why:** 11-14 pcb-nigxm (score v71) went ready when builder pcb-fzfis closed while the E530 job (pcb-grj9j) still had ~1.5 h left.

**How to apply:** at PLAN, for each ready referee bead check `tools/gpu-run --status`; if a job is running, `bd dep add <score bead> <running job's referee bead>` (A depends on B), then `bd show` to confirm direction. A dep beats a defer: no idling if the job ends early. See [[plan-launch-bead-slot-check-first]].
