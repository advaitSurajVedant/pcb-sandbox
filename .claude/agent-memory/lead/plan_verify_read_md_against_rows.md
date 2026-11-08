---
name: plan-verify-read-md-against-rows
description: Builder read.md said mask_bridge 19 vs 199 (E450 c1); rows.jsonl had 199/199 — check rows before citing a striking number
metadata:
  type: feedback
---
A striking gap in a builder read.md (E450 c1 "mask_bridge 19 vs 199") was a typo; rows.jsonl had 199/199 and shorts 0/0.
**Why:** capped drc_errors (200) hides which arm has which error types; a typo would have flipped the DRC verdict or put a false claim in STATUS.
**How to apply:** before a gate call or a STATUS line, pull the per-arm DRC fields (drc_shorts, mask_bridge, by type) from rows.jsonl in one call. Related: [[plan-same-job-control-reversed-load-calls]].
