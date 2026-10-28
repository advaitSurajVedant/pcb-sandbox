---
name: plan-slot-held-reuse-proven-engine-new-file
description: When the builder's one job slot is held for hours, fill the free third experiment slot with a foreground replay that reuses a just-proven engine; spec "new file only" so the running job's late imports are untouched
metadata:
  type: feedback
---
At PLAN c20261028-013117 the builder slot was about to hold E190's 3 h full-route job, E191's launch was blocked on it, so later builder steps would idle. Opened E192 (lift-and-relay for 44 wire-blocked opens) as the third slot: past rip-ups (E115, E132, E137, E139) all failed on the re-lay engine; E190's gated one-connection search at board clearance had just closed 18 with 0 new errors, so the engine is the new part.

**Why:** idle builder rounds cost money and time; a foreground replay on saved boards needs no job slot. The running job imports router/fr_keepout/last_pass.py late (last stage, hours in), so editing it mid-job would change the job.

**How to apply:** when a long builder job is about to start and the queue behind it is blocked, check the free slot and the last GO's engine; spec the follow-up as a new file importing the engine, one board per foreground call under 550 s, pre-ruled GO and a STOP on the engine's failure rate. See [[plan-job-slot-held-replay-stage-on-snapshots]].
