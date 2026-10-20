---
name: review-lever-gate-failed-read-work-files-for-cause
description: REVIEW when a builder smoke misses the launch gate (fixed region wires raise the main pass's start count): 3 rg calls on the work files find the likely cause for the next spec
metadata:
  type: feedback
---
fr-regions step 3 (c20261020-081238): after the unit fix the main pass still started at 622 (> 613 without the
switch). A start count ABOVE the baseline means the inserted fixed wires are loose pieces, not joined to pads.
Three cheap rg calls on runs/builder/<line>/<smoke>_work/.../fr-work found the likely cause: the net token of
179 of 241 `(type fix)` wires was unquoted with ~{ } while board.dsn's network section quotes it.

**Why:** the builder's own guess ("wires are obstacles") gave no fix; a token-level diff of the inserted lines
against the DSN's net list turned it into a 1-line spec and an early-park gate for the next step.
**How to apply:** when a gate on a stored log fails, rg the "started ... for N unrouted" line and the pass lines,
then compare the inserted text with the file's own form (units/resolution, net quoting, padstack names) before
the PLAN specs the fix. Put the failed gate in the launch bead with --append-notes. Related:
[[review-killed-smoke-partial-logs-lever-check]].
