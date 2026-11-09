---
name: plan-builder-followup-bead-relabel-and-chain
description: Builder-made follow-up bead came as role:lead with 2-line spec while the old next-step bead got unblocked (E483 s1b) → relabel, respec, chain old bead behind it
metadata:
  type: feedback
---
When a builder step fails an extra gate and creates its own follow-up bead (E483 s1 → pcb-h6hxb), it may be labeled role:lead with a stub spec, and the previously chained next bead (s2) becomes ready because its only dep closed → the builder would burn a step on "s1 failed, stop".
**Why:** 11-09 E483: s1 passed the registered check but failed the pad gate added in the bead; s2 was claimable.
**How to apply:** at PLAN, `bd update <id> --add-label role:builder --remove-label role:lead` (not -l), full spec, `bd dep add <next> <followup>`. Also: a "keep original paths" fix must be pad-checked on the PLANNED layers, not the laid ones; say whether the registered check or only the bead's extra gate failed. Related: [[plan-step-count-start-done-twice]].
