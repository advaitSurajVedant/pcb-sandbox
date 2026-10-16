---
name: plan-bd-append-notes-and-referee-rows-over-builder-table
description: PLAN c20261016-000437 - `bd update --notes` REPLACES a task's notes (use --append-notes; recover via bd history --json); a builder's cluster table from older routes can contradict the Referee's rows (annular 21/24 vs 0 under e9)
metadata:
  type: feedback
---
1. `bd update <id> --notes "..."` overwrites the notes (a warning says so). Use `--append-notes`. To recover:
   `bd history <id> --json` is a list of {CommitHash, Committer, CommitDate, Issue}; take Issue.notes of the newest
   entry whose notes differ from now, then `bd update --notes old+new` (script in runs/lead/oldnotes.py).
2. The STATUS Risk "annular on 21 of 24 place-v2 boards" came from the builder's re-score of older stored routes
   (pcb-mufj table); the Referee's e9 rows of placement-v4 show NO annular_width at all.
**Why:** an overwritten Referee note loses its launch record; a stale cluster would aim a block at a non-problem.
**How to apply:** before a cluster claim drives a spec or a Risk, tabulate the Referee's own rows
(runs/eval/<run>/<suite>/rows.jsonl: tiers.detail / t3_kinds.by_type). Related:
[[review-split-cluster-by-owner-stage]].
