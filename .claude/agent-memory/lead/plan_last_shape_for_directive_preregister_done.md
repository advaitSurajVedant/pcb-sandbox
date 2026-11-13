---
name: plan-last-shape-for-directive-preregister-done
description: When a directive's shapes keep failing (D016: E450/E507, E531 CLASH 1/11), spec the last cheap shape with a pre-registered "directive done" branch (E532)
metadata:
  type: feedback
---
A directive whose carrier diag fails (E531 twin copy FITS 1/11, pattern only on 120-ch) gets one last cheap offline shape (E532 whole array from one template), with ARRAY-CLASH pre-registered to `directive done` + evidence chain, not a 4th shape.
**Why:** diagnose counter 186 with no gain; a second offline diag after a fail would be churn. Also `exp similar` with layout words missed the mechanism (locked pre-laid copper = E477/E520) — re-run with mechanism words and say in --why-new why it differs.
**How to apply:** for any directive at its 3rd failed shape, the next bead's CALL maps to either a real arm test or `directive done`. See [[plan-strategy-option-repeat-check-mechanism-words]].
