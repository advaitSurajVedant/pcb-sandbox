---
name: plan-fold-short-launch-into-main-bet-step
description: When one job end gates a short side launch and the main bet's read, have the builder do both in one step so the main bet keeps every other step
metadata:
  type: feedback
---
A 1-call side launch (E231 ny7v) queued before the main bet's read (E229 bopl) made 3 non-main builder steps in a row (hv9y, mtpi, ny7v). Fix used 10-30: note on the launch bead "after closing, continue in the SAME step with <main read>", read bead keeps its dep on the launch.
**Why:** the main bet must get at least every other builder step; an idle job slot also costs.
**How to apply:** when a job end frees the slot, the launch goes first but inside the main-bet step. Also: once the job is done, read its summary.json yourself (1 call) and put the numbers + missing pieces (e.g. autopsy KeyError) in the read bead's notes. Related: [[plan-launch-before-read-when-slot-frees]].
