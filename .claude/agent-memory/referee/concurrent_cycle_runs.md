---
name: concurrent-cycle-runs
description: tools/pcb cycles start their own role sessions in the same working tree and auto-commit; check for an active run of the same bead before resuming work, and never edit shared files in parallel
metadata:
  type: project
---
Seen 2026-10-07: while session 6ca32940 (a resumed interactive referee) was finishing pcb-hju, the human
started a cycle (tools/pcb, cycle 20261007-1351-c1). The lead planned "finish pcb-hju in ONE referee run",
and a headless referee session (25add155, not visible in ListAgents) edited the same RFC, memory files and
scoreboard/baselines/ in the same working tree. Commits also appeared that I did not make:
"referee: <what it did>" (an end-of-session sweep that committed my untracked files) and
"human: changes made outside a cycle".

**Why:** two referees editing one RFC clobber each other, and a resumed session's plan can be stale
(the lead may have rewritten the bead notes in the meantime).
**How to apply:** when resuming a task, first run `bd show <id>` (notes/comments from the lead or a cycle),
`git log --oneline -5`, and `ls -t runs/state/sessions | head`. If another run owns the task, stop editing
shared files and pass findings via `bd comments add <id> "..."`. Before committing, `git diff HEAD`
the files you plan to stage and stage explicit paths only. See [[sandbox-pid-namespaces]].
