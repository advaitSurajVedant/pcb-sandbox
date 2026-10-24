---
name: plan-ceiling-job-designer-placements-fail-p0
description: A ceiling test "our router on the designers' placements" loses many boards to our own P0 check (designers overlap courtyards); pre-rule the bar on P0-legal boards only
metadata:
  type: feedback
---
E071's ceiling job (Router v40 on the designers' placements of 16 hard place-v2 boards) skipped 9 of 16: the designer
placements fail our P0 check (courtyard or pad-box overlaps, e.g. small parts inside a chip's pad box), so they were
never routed (T2 0). The pre-rule "clean on fewer than 4 of 16" was then only decidable by the 7 legal ones (1 clean).

**Why:** our P0 rule is stricter than many designers (they overlap courtyards); a ceiling count over all boards mixes
"unroutable" with "never routed".
**How to apply:** when speccing any test on designer files (placements or copper), first say how P0-illegal ones count
(skip and report, or route anyway informational), and write the stop bar over the legal ones. Result itself: on the
legal designer placements v40 still fails 6 of 7 -> routing, not placement, is the gap (led to E074 traffic plan).
Related: [[plan-lever-ceiling-before-next-idea]], [[plan-designer-copper-check-exists-before-spec]].
