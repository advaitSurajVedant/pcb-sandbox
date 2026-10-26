---
name: plan-bd-update-notes-replaces-use-append
description: bd update --notes REPLACES a task's notes (lost d7l7's deferral history 10-25); use --append-notes; a bundle test that ties its control arm hands its directive to the next fix as an arm
metadata:
  type: feedback
---
`bd update <id> --notes "..."` overwrites the existing notes (bd warns only after). Use `--append-notes` for every
lead note on an existing task. Lost history is not in git (.beads is embedded dolt; `bd history` shows titles only).

**Why:** PLAN 20261025-220221 wiped the release task's deferral history and the read/measure tasks' notes.
**How to apply:** in runs/lead/<cycle>.py scripts, `bd update ... --append-notes`. 

Same PLAN: E124 (D003 bundles) tied its control (bundle 9 = one wire 9) and the rejects pointed at another cause
(freed net's own via hit fixed tracks) -> stop, keep D003 alive by planning the same comparison as an arm of the fix
for that cause (E123's via-spot follow-up), not directive done. See [[plan-directive-measured-where-n-a-reopen-unrun-exp]].
