---
name: plan-long-wave-launch-side-work-and-runner-gap
description: PLAN that launches a multi-step background measurement (waves): what side work is safe during a wave, and how to rule a job-runner gap found in the launch notes
metadata:
  type: feedback
---
When ordering a multi-hour wave series (PLAN c20261014-164658, e8 S8 dev waves):
- Read the wave tool's post-reading conditions before allowing side work: there it failed only on git status of eval/
  plus a fixed list of orchestration files and on a 1-min load above 21.4. So new files elsewhere in scoreboard/tools
  are safe mid-wave; edits to eval/ or the listed files, and any routing (builder included), are not.
- A runner gap the Referee reports (e.g. subset runs can't read a new suite layout) is usually needed by MORE than
  the verdict it names (here also S8's "noisy boards twice"): rule a Referee-area wrapper over an eval/ edit (no
  release, no human wait) and order it in the same step as the launch, while the wave runs.
- Reopen the pending version's scoring task at once, blocked (bd dep add) by the wave task, candidate named in a note.
- Mid-series PLAN (c20261014-200051): leave the wave task in_progress (the Referee starts from it) and give the
  builder nothing: the driver then waits up to 180 min on the job instead of running ~$1 empty cycles; the old
  "reopen in_progress beads" rule (planning_rules) is for tasks the role would otherwise skip. Progress = the
  wave's *-record.json (runs[].status/rows/censored), not out.log (empty).
**Why:** an eval/ edit would be a release question and stall the bars; idle wave hours are free for code-only work.
**How to apply:** one task for launch+polls (step 1 ≤30 calls, later steps ≤8), order in a short comms/plans file.
