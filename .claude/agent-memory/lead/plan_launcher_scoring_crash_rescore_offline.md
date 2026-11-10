---
name: plan-launcher-scoring-crash-rescore-offline
description: Job finished but launcher's post-route scoring crashed (E485: autopsy.py board prints 2 JSON objects, json.loads 'Extra data') -> undefer read bead, offline rescore step + budget +1, never relaunch
metadata:
  type: feedback
---
When a multi-hour job finishes early/on time but rows.json holds only arm/exit/route_s plus score_err, the routed boards
and stages/ are still on disk: re-score offline, never relaunch.

**Why:** E485 (11-09) dry-runs checked the launch but not the scoring branch; `tools/autopsy.py board` prints two JSON
objects, so `json.loads(stdout)` failed on all 3 arms after ~9900 s each. Parse with `json.JSONDecoder().raw_decode`.

**How to apply:** at PLAN, poll the job even if the read bead is deferred (it finished ~1 h before the defer time);
undefer the read bead, strip its "if not finished" branch from the description (not just notes), add +1 budget
(`lab.py exp budget --add 1 --why`), split rescore+table (step N) from gate/call/lesson (step N+1, bd dep). Future launch
beads: dry-run the scoring part on an existing routed board too. Related: [[plan-long-job-defer-read-bead]].
