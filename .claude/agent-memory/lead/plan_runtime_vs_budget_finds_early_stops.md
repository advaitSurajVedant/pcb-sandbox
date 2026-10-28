---
name: plan-runtime-vs-budget-finds-early-stops
description: Scorer summary.json rows carry runtime_s and budget_s; comparing them on unclean boards names time-lever targets before any autopsy (E186, 10-28)
metadata:
  type: project
---

A finished scorer run's runs/eval/<run>/<suite>/summary.json has rows with runtime_s and budget_s (clean flag sits inside
tiers, not on the row; aggregate.clean_pass_rate gives the count). Under e14 r1 v40 stopped at 59-81% of budget on
120ch, ExG, karabas, PSLab while Aleste used 99.7%: that gap was the target for diagnose E186.

**Why:** the time plan (8.2) says an open free path on a board that stopped before its budget is the router quitting
early; this check is one cheap read, no autopsy needed.

**How to apply:** at a PLAN after a bar run ends, print runtime_s/budget_s for boards over 300 s before choosing the
third slot. Inline python with braces+quotes is blocked by the Bash guard: write the script to runs/lead/ first. Also
check gpu-run --status of jobs whose tasks are deferred: the bar run ended 30 min before its 06:15Z defer.
Related: [[plan-check-defer-time-utc-vs-local]], [[plan-deferred-read-start-when-bar-boards-done]].
