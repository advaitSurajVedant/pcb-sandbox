---
name: bd-notes-append
description: bd update --notes REPLACES the notes; use --append-notes (overwrote history twice)
metadata:
  type: feedback
---

Use `bd update <id> --append-notes "..."`, never `--notes`: `--notes` replaces the whole notes field (happened at step 1b and
again at 1d on pcb-bq5; history had to be restored by hand).

**Why:** the bead's notes carry earlier steps' outcomes the lead reads.
**How to apply:** every bd note write. Also: bash heredocs containing braces plus quotes get rejected by the sandbox; write
files with the Write tool.
