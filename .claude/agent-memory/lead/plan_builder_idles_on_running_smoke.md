---
name: plan-builder-idles-on-running-smoke
description: Builder kept an in-progress bead whose smoke job was running and ended its step idle (E579 12-06) while a no-launch write bead (E580 launcher) was ready
metadata:
  type: feedback
---
When a builder bead waits on a running job, its step ends with "nothing" (in-progress first rule) even if another builder bead is ready.
**Why:** 12-06 00:53 step wasted: e579 smoke running ~34 min, pcb-n60ck (write-only E580 launcher) sat open.
**How to apply:** at PLAN, when a builder bead's job runs, prepend to that bead's description "while the job runs, claim <next write-only bead> in the same step, no launch". See [[plan-note-correction-not-read-rewrite-description]].
