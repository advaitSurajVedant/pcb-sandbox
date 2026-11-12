---
name: plan-offline-count-is-floor-check-ground-truth
description: Offline diag call read on a measure that undercounts its own ground-truth board (E522 P8000 5 v 17) → treat as floor, split boards, override threshold
metadata:
  type: feedback
---
A pre-registered threshold read on an offline proxy can fire wrongly when the proxy misses the case it was built from.
E522 (lost-copper net-length proxy) found 5 lost on P8000 where the rings intervention proved 17; its "<10 off P8000 →
NEVER-LAID" call would have closed the line. I overrode it: reliable only on boards with 0 deletions (43 opens), open
on deletion boards (67), and took the clear signal (ExG 8/11 lost) into E523 scoped margin.

**Why:** a measure's miss rate on the one board with ground truth bounds what its threshold can mean elsewhere.
**How to apply:** before acting on a diag CALL, compare its number on the ground-truth board; if it undercounts, write
the lesson as a floor, split boards by where the proxy is valid, and don't let the branch fire. Also: an option that
"needs a why-new" — run exp similar and read the top lesson before planning it (option 4 = E509, died at once).
Related: [[plan-prereg-rule-fires-off-mechanism-override]], [[plan-split-fix-drop-part-keep-its-board]].
