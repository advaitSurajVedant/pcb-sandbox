---
name: plan-handoff-fix-per-board-export-check
description: A lane hand-off fix proven on one board (E308 karabas 0 mm missing) still lost 129 mm on P8000's applied lanes (E313 sc0t); read missing_mm, not ungated_missing_mm, per board before launch
metadata:
  type: feedback
---
The E308 hand-off fix (lanes reach Freerouting as fix wire) read 0 missing on karabas, but on P8000 the same pipeline's
export check said missing_mm 129.1 on 8 of 9 lane nets while ungated_missing_mm was 0 (the loss was on APPLIED lanes).

**Why:** E306 showed copper missing from the dsn is where Freerouting lays other nets on our lanes (63/68 clashes);
launching with it would confound the lane test and cost a 2 h job slot.

**How to apply:** before any lane launch on a new board, the spec runs the 1 s front-end export check on THAT board and
reads the total missing_mm (both fields). Over 5 mm: one no-routing fix step first, capped (launch anyway next step with
the per-net list so the read splits seen vs unseen lanes). Related: [[plan-fr-ignores-fixed-copper-start-at-pad]].
