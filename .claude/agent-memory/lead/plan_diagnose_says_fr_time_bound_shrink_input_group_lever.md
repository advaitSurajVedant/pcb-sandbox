---
name: plan-diagnose-says-fr-time-bound-shrink-input-group-lever
description: When a diagnosis says Freerouting runs out of time (settings frozen), the next experiment changes which nets its first run sees, lever "group", not fr-wrapper
metadata:
  type: feedback
---
When a diagnosis finds Freerouting time-bound inside pass 1 (E093 Aleste: 1642 items, 380 s, 672 left), its time limit and passes are frozen, so open a "group" lever experiment that changes which nets its first run sees (E094: power nets out, v40's later stages join them). Do not use fr-wrapper for this.
**Why:** lab.py's fr-wrapper lever counts as frozen settings. v40 already pours power after the whole pipeline (stage 12; E050), so "pour power" alone is not new. The new part is the first run's net list.
**How to apply:** --why-new must name E050. Step 1 = a foreground probe of Freerouting alone (≤560 s) with a pre-ruled go: signal opens halve and ≥150 s left. Count signal vs power among the full run's unrouted first. Bash: several heredocs in one command can be refused by the parser ("Parser skipped input"); use Write for files. See [[plan-lever-ceiling-before-next-idea]].
