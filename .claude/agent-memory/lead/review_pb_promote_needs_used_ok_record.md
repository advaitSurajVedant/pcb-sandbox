---
name: review-pb-promote-needs-used-ok-record
description: tools/pb.py promote refuses "no successful reuse" even when verified_by lists 2 tasks; check the user's handoff names the draft, record `pb.py used <name> ok`, then promote
metadata:
  type: feedback
---
`tools/pb.py promote` counts only `tools/pb.py used <name> ok` records, not the draft's verified_by list.

**Why:** REVIEW c20261023-021959-c1: screen-router-version-stop-after-run1 had verified_by [pcb-gw0s, pcb-olus] but 0 ok, and promote refused it. The Referee had updated verified_by and never called `used`.

**How to apply:** at the curation step, if a draft's verified_by has 2 or more tasks, first check that the role's handoff for the 2nd task names the draft and that the task ended well. Then run `tools/pb.py used <name> ok` once and promote. Don't use --force.
