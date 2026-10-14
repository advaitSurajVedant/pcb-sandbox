---
name: review-reader-plumbing-candidate-writable-rule-file
description: REVIEW of a step that copies rule/side files beside the scored board: check whether the scorer reads rules from a file a candidate can write (placed board's folder)
metadata:
  type: feedback
---

When a Referee step makes readers carry files (rule file, neck file) beside the board the scorer gets, find by rg
which path each check takes its rules from (width limit, DRC `rules_from=inp`, neck lookup) and what `inp` is in each
reader. In e2e (placement), `inp` is the PLACED board, so a file a placer writes beside it wins unless the reader
overwrites it with the input's (S6a, 2026-10-14: neck file overwritten, .kicad_pro not -> R16).

**Why:** a "carry the file" step can look complete (tests green, frozen diff empty) while leaving the candidate able
to set its own rules; the Referee flagged it only as "not checked".

**How to apply:** rule the fix as reader plumbing scoped to the new suites only (old suites byte-for-byte unchanged),
with a made-up test both ways; check today's placers by code read (router/search/*: they copy the input's file) to
say whether anything pending is touched. Related: [[review-release-needs-reader-code-beyond-approved-patch]].
