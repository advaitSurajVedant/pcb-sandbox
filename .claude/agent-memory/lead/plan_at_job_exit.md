---
name: plan-at-job-exit
description: PLAN that sees a long Referee job end with exit 0 and has several Referee steps waiting — which goes first, how to steer, and how to answer a "replacement boards" question without a builder bead
metadata:
  type: feedback
---

At the PLAN that sees a Referee job's exit code 0, order the NEXT job's launch step first, and the steps that route nothing (noise floors, champion file, release request) after it, beside the job.

**Why:** the Referee has one step per cycle and one job slot. On 2026-10-10 (PLAN c20261010-144258) four Referee steps waited after the e6 A/A job: launching joint-search-v1's gate 1 job first let about 2 hours of job time overlap three no-routing steps; the other order would have left the slot idle for a cycle each.

**How to apply:**
- Steer with beads: the launch bead is the only in-progress one (bd undefer, then bd update --status in_progress); defer the in-progress bead whose next step routes (it waits for the job's exit); leave ONE no-routing bead open and ready, or bd ready is empty after the launch bead defers itself and the driver job-waits instead of running the no-routing cycles.
- A scoring bead whose step 1 has "one board first in the pinned tree" already covers the harness risk: no builder pre-flight task (it would spend the line's last step before its gate).
- "How many replacement boards does the pool have?" is answered by arithmetic on the suite manifest: jq .filter_counts of data/manifests/<suite>.json; candidates minus every drop count = selected means no spare candidate passes the filters. Put the count in the release bead's note, make no builder bead.
- Load after the fact: runs/state/load.tsv (pcb heal, one line per 10 minutes since 2026-10-10 13:01; first line names the columns, per-CPU busy % last). sar has no data on this PC.
- Bash: a pipe into tail or a relative-path jq after `cd` is refused; use absolute paths and no pipe after bd commands.
- No builder task is an allowed outcome when the active line waits at a gate and the exploring line's last step waits for its first Referee row; say so on the [builder] line with the reason. See [[wait-cycle-tasks]] and [[gap-between-verdict-jobs]].
