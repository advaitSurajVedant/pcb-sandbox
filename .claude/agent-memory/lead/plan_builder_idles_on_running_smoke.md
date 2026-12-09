---
name: plan-builder-idles-on-running-smoke
description: Builder kept an in-progress bead whose smoke job was running and ended its step idle (E579 12-06) while a no-launch write bead (E580 launcher) was ready
metadata:
  type: feedback
---
When a builder bead waits on a running job, its step ends with "nothing" (in-progress first rule) even if another builder bead is ready.
**Why:** 12-06 00:53 step wasted: e579 smoke running ~34 min, pcb-n60ck (write-only E580 launcher) sat open.
**How to apply:** at PLAN, when a builder bead's job runs, prepend to that bead's description "while the job runs, claim <next write-only bead> in the same step, no launch". See [[plan-note-correction-not-read-rewrite-description]].
Repeat 12-08 19:50 (E601 table bead P0 waiting on job, E604 offline launcher P1, both in progress): builder took the P0 one and idled. Stronger fix: wait bead → open + `--defer <ETA ISO Z>`; offline bead → P0 with a "NOW: do step 1 this step" first line (--body-file). Never leave a job-wait bead in progress above offline work.
