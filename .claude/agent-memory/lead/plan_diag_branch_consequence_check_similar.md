---
name: plan-diag-branch-consequence-check-similar
description: A diagnose's pre-written branch consequence can be an already-closed idea (E515 BLOCKS-NEIGHBOURS -> bus+crossers layer plan = E478, 0.53) — run exp similar on each branch's consequence
metadata:
  type: feedback
---
Before STATUS promises "if branch X then next bet Y", run `lab.py exp similar "<Y>"` on each branch's consequence.
**Why:** 11-12 E515's BLOCKS-NEIGHBOURS branch led to "plan bus + its crossers' layer together", which is E478 (closed). Also the call had a gap (>=4 v 0), and "new opens" had no set definition while totals hid ~10-id churn.
**How to apply:** each diag call gets set math (NEW/GONE ids), a MIXED gap branch, and consequences checked against closed experiments; if all branches lead to the same next bet, say so. Related: [[plan-prereg-call-gap-branch-fallback-effect]].
