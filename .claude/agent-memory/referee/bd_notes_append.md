---
name: bd-notes-append
description: bd update --notes REPLACES a bead's notes (lead's plan notes live there); always use --append-notes
metadata:
  type: feedback
---
Use `bd update <id> --append-notes "..."`, never `--notes`, when recording a step's outcome.
**Why:** on 2026-10-14 (pcb-mrxc) `--notes` wiped the lead's four PLAN notes; I had to restore them from memory.
**How to apply:** every bead note write; if it happens again, restore the lost text with --append-notes and say so
in the handoff.
