---
name: review-milestone-trivially-met-by-fallback-add-coverage-share
description: A milestone "new core does X, fallback does the rest, clean >= champion" can be met by a near-inert core; pre-rule a coverage share the core itself must make
metadata:
  type: feedback
---
When a milestone reads "the new component does X legally, hands the rest to the fallback (Freerouting/champion), and matches the champion's clean count", a component that does almost nothing passes it, because the fallback carries the clean count. Seen at bundle core step 1 (2026-10-23, pcb-bcvs): legal, but 22 of 617 connections made by the core.

**Why:** the next line (search net) starts at that milestone; starting it on an inert core wastes its protected steps.

**How to apply:** at the first REVIEW that shows coverage, pre-rule a share the component itself must make (bundle core: >= 4 in 5 of the connections inside the ribbons found by the step-1 rule, rule not narrowed, each leftover listed with a reason), add a share column to every builder table, and tell the owner in a plain [human] line ("No answer needed; write a different share under this line"). It is a reading, not a goal change, so no RFC. See [[plan-owner-new-plan-with-own-beads]].
