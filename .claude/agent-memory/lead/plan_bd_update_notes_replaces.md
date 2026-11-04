---
name: plan-bd-update-notes-replaces
description: bd update --notes REPLACES a bead's existing notes; use --append-notes to add a lead note to a Referee/builder spec
metadata:
  type: feedback
---

`bd update <id> --notes "..."` overwrites the bead's notes (11-04, pcb-s0xs7 lost its bar note; restored by hand).

**Why:** Referee and builder beads carry bars and launch facts in notes; losing one silently changes the spec.

**How to apply:** always `bd update <id> --append-notes "..."` at PLAN; if a replace happened, re-append the old text at once.
