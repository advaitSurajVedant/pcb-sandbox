---
name: plan-match-opens-by-net-pad-not-drc-position
description: Finisher/fill measure steps that match opens by DRC-report position miss "free"-class opens (E260 s1 skipped P8000 6 + PSLab 1 of 21) → spec net + pad-position match from the input board
metadata:
  type: feedback
---
When a builder step tries a fix per open connection, spec how opens are matched: by net name + the two pad positions
read from the input board, not by the DRC report's position. E260 s1 matched by DRC position and found nothing on
P8000 (6 power opens) and PSLab (1), so 7 of 21 were never tried and the step landed between its go/stop lines
(8 joined; 12 needed).

**Why:** DRC lists "free"-class opens differently from walled ones; a position match silently drops them and the
count reads as a failure of the fix.

**How to apply:** in any per-open finisher, fill or rip-up bead, write "match opens by net + pad positions from the
input board" and ask for a tried/untried count per board in the table. Related: [[plan-walled-are-power-pins-local-zone]].
