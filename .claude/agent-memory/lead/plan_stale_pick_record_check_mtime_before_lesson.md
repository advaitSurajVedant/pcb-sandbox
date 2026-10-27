---
name: plan-stale-pick-record-check-mtime-before-lesson
description: Run-both harness NO-GO read from score.json while its pick.json was from an earlier void run (E176 pick.json 08:32 vs score 10:03) — check mtimes; first step of the follow-up scores each route's saved board
metadata:
  type: feedback
---

When a "run both routes, keep the better" version fails its pre-ruled bar, check the mtime of the per-arm pick
record against the score file before writing which route lost. E176 (2026-10-27): score.json 10:03 (rules rerun)
but pick.json 08:32 (void run without rules: v40 74Logic 227, wavegen 28, PSLab 139). So it was unknown whether
the plan route or the v40 route made 74Logic's 102 rule errors and wavegen's 16 opens.

**Why:** a lesson must name the failing part; a stale pick record would blame the wrong route, and the plan route
showed a real gain (120-ch 64→30, PSLab 67→25) that a wrong lesson would throw away.

**How to apply:** `ls -la --time-style=+%H:%M` on the run folder in the PLAN; if the pick record predates the run,
stop with "not yet measured" and make the next exp's step 1 a no-routing per-route scoring on saved boards
(E181), with branches written before reading. Related: [[plan-harness-pick-key-prepour-keeps-illegal-arm]].
