---
name: plan-accepted-rfc-check-code-applied
description: An accepted RFC may be only partly applied (count-once bundle score accepted 11-03, never in autopsy.py); three diagnoses (E459-E461) chased the inflated number
metadata:
  type: feedback
---
Before targeting a number the brief prints, check that any accepted RFC about how it is computed is actually in the code (rg the function). The 10-30 count-once bundle RFC was "accepted" 11-03 but only its layer-name part was applied; bundle_report still sums per pair, so Aleste's 5806 mm gap was ~1992 mm distinct (RAM chain x15). STATUS also kept asking an RFC question (cap rule, 11-07) that was already accepted and applied.

**Why:** E459-E461 and the STATUS "three quarters of the shortfall" claim rested on the inflated sum; E255 had already measured count-once (0.457) on 10-30.

**How to apply:** at PLAN, grep `^status|^decision` in RFCs STATUS cites as open, and for accepted ones grep the code path. Inflated measure → builder counts in script (E462) and a [human] line asks to apply it. See [[plan-topn-diag-sum-vs-target-gap]].
