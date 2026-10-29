---
name: plan-bd-notes-flag-wipes-again
description: bd update --notes REPLACES a bead's notes; wiped pcb-w7jo and pcb-264u again on 2026-10-29 although env_facts says so; always --append-notes
metadata:
  type: feedback
---
`bd update <id> --notes "..."` replaces every earlier note; only `--append-notes` adds. The rule sat in
env_facts_for_planning.md (line ~117, from 10-15) but that file is not auto-loaded, so on 2026-10-29 (PLAN
c20261029-112112-c1) I wiped two beads' lead notes again and had to retype them from the bd show output I had just read.

**Why:** lost notes carry spec changes (labels, order, pairing) that a fresh builder needs; recovery only works if the
old text is still in context.
**How to apply:** every bd note in a PLAN uses --append-notes. If a note must supersede, append a line saying so.
Before any bd update on a bead with notes, read `bd show` first so the text can be restored. See [[planning-rules]].
