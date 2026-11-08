---
name: plan-code-read-cause-verify-in-version-step1
description: When a diagnose names a cause read from code (not a rerun), open the version exp and make step 1 a no-job log that verifies it, instead of another diagnose
metadata:
  type: feedback
---
E447 found ribbons of 2+ never get one wide gap at a part (0/57, 5/22) but the "width rule" reason was read from code, planner not rerun. Opened core E448 (budget 4) with step 1 = planner-only log: did the search reach the part and get refused (fix lanes/corridor) or never try it (fix search cost)? lab.py let E448 open at 5 non-diag open (scoring exps over cap did not refuse).
**Why:** diagnose repeat watch at 136; another diagnose stalls the main bet; the fix site differs by class.
**How to apply:** check met + cause from code → version exp, step 1 verifies the fix site; plan-time done-when so it doesn't wait on busy slots.
