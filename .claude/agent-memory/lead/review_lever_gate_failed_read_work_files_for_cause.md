---
name: review-lever-gate-failed-read-work-files-for-cause
description: REVIEW when a builder smoke misses a lever gate (fixed region wires raise the main pass's start count): a cause read from rg counts must be checked by a byte-exact script before it becomes a spec; mine was wrong (179 vs 15)
metadata:
  type: feedback
---
fr-regions step 3 (c20261020-081238): after the unit fix the main pass still started at 622 (> 613 without the
switch). A start count ABOVE the baseline means the inserted fixed wires are not joined to pads. My rg read of
the work files said 179 of 241 `(type fix)` wires wrote ~{ } nets unquoted where the network section quotes them.
WRONG: the builder's byte-exact check (scripts/fr_regions_netcheck.py) found 15 of 241 unmatched; fixing them
(241 of 241) left the start at 622 (pcb-ynoo, c20261020-083039), and the line parked by the pre-set gate.

**Why:** an rg pattern count is not a byte-equality check (many ~{ } nets are unquoted in BOTH places); a step
was spent on a cause that was a minor one. The pre-written early-park clause saved the window.
**How to apply:** when a gate fails and I suspect a format cause, put the exact check script in PART 1 of the
fix bead with "if it finds few, say so and stop before the fix" — or run the builder's existing check myself
(read-only) before speccing. Keep pre-writing the early-park clause in the bead. Related:
[[review-killed-smoke-partial-logs-lever-check]].
