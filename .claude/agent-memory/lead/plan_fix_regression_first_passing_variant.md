---
name: plan-fix-regression-first-passing-variant
description: When a shape fix wins one count but regresses another (E453 s3 pad hits 7->23), spec per-decision "take the first variant that passes" + a join predictor, not a new shape
metadata:
  type: feedback
---
A plan-time fix that keeps the gains (E453 s3: base 8/8 kept, nobend 36->0) but raises rejects (pad-hit decisions 7->23) with a named cause: spec per-decision fallback across the flagged variants (newest first, then older, then plain), plus a cheap predictor (join the new rejects with the old table by decision id).
**Why:** each variant is already behind a flag and the checker already rejects; a per-decision best is one change and bounds the regression at the older variant's count. Gate on "rejects <= older variant's" rather than zero when rejects fall back to legal plain copper (say so in STATUS).
**How to apply:** extend once (exp budget --add N --why), gate routed test on the re-table; launcher edits mean launch next step [[plan-launcher-edit-one-step-before-launch]].
