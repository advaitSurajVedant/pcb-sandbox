---
name: review-park-last-active-line-never-idle-to-queued-reopen
description: REVIEW parks the only active line while a parked line's reopen step is already queued → Never idle names that reopen, no WAITING; update the open [human] question with what the park means for it
metadata:
  type: feedback
---
When REVIEW parks the last ACTIVE line (tidy-small, 10-22 c035037, park clause 11 of 13 on vias, 0 on bends) and another
parked line already has a ready reopen step (fr-keepout's pcb-f1t0), program.md's Never idle is met by that reopen:
say so in the ledger row's status cell, the History line and STATUS Now; WAITING FOR OWNER is not due.

**Why:** Never idle wants the line closest to a gain; a queued reopen with a pre-ruled read is exactly that, and an
empty cycle or a premature owner question would waste steps.

**How to apply:** also append a dated plain-words "Update" sentence to the still-unanswered [human] line the parked line
waits on (what the lever did, what (A) would now score as is, what no answer means), and leave the RFC open.
Related: [[review-last-line-parks-ask-human-with-default]], [[review-write-waiting-for-owner-when-condition-met]].
