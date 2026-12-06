---
name: plan-branch-note-from-truncated-check
description: Branch consequences written from a cut-off exp show diverged from the registered check (E579 EPAPER-ONLY "stop" vs registered "find trigger") — print check field in full first
metadata:
  type: feedback
---
Before writing a bead's branch consequences, print the experiment's `check` field in full
(`lab.py exp show E<n> | python3 -c "...print(d['check'])"`); `head -30 | cut` truncates it.

**Why:** E579 (12-05): my note said EPAPER-ONLY/CANARY-LOSS -> stop; registered check said find trigger / per-board gate.
Also the read job was running ~23 min while cycles are ~2.5 min apart: gate the read bead with `bd update --defer <ISO Z>`
(check `date -u`; local is UTC-8) and say "poll-only step: no exp step logged".

**How to apply:** builder writes s1.md + branch name; the lead rules consequences (exp budget/stop) at PLAN. Add a
TIME-CONFOUNDED branch when arms share cores with a Referee job. See [[plan-score-bead-gate-by-dep-not-text]].
