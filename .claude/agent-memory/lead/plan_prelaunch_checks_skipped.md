---
name: plan-prelaunch-checks-skipped
description: Builder launched E599 job without answering pre-launch checks written at the top of the bead description (12-08); checks in prose don't gate a launch
metadata:
  type: feedback
---
Pre-launch checks written as "STEP 2, BEFORE LAUNCH" in a bead description were skipped: builder launched e599-20261208-072401 and reported only id+ETA (pick order, parts moved, spots_for forced: none answered).
**Why:** builder follows the bead's prior NEXT STEP note (launch command) over prose checks; the job then runs on an unverified premise ("21 record results stand").
**How to apply:** make a pre-launch check a gate the launcher enforces (assert/exit) or a separate blocking bead; if skipped, don't kill the job: move the check to offline work and make the Referee bead's word conditional on it. Related: [[plan-same-sha-with-pinned-variant]].
