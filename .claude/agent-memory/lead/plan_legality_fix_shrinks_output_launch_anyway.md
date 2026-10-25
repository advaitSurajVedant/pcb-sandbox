---
name: plan-legality-fix-shrinks-output-launch-anyway
description: When a builder's legality fix gives 0 DRC on our piece's wires but shrinks what it lays (E096 core 41 -> 27 nets, floor 42 missed), launch the full test anyway as STEP 0 of the foreground task and pre-rule a "survives but too few" lesson in the read.
metadata:
  type: feedback
---
A fix that makes our own piece legal can cost output (E096 s1: mask-gap fix, core nets laid on 120-channel 41 -> 27; the dry floor of 42 missed). Don't spend a step recovering output before the full test: the test decides whether legal wires survive the hand-off at all.

**Why:** the hypothesis is "legal wires survive legalize and help"; that needs the job's numbers, and the builder slot was free. Recovering lanes first is an open-ended change with no evidence it matters.

**How to apply:** launch via gpu-run as STEP 0 of the next foreground task (other bet), p0; read task p0 blocked-by it; the read spec names the fallback lesson ("wires survive but too few nets laid: X vs Y") so a miss points at the next part. Specs with quotes go in comms/plans/<cycle>-*.txt + `bd update --body-file`. See [[plan-slot-frees-main-launch-before-side-read]].
