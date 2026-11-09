---
name: plan-slot-full-check-scoring-free-rule
description: Brief shows "3 of 3 open" but scoring exps with no open [E<n>] builder bead don't count in lab.py exp new (11-07 RFC applied) — just open the version exp
metadata:
  type: feedback
---
When the brief says 3 of 3 open and all are "scoring", `lab.py exp new` still lets a non-diagnose exp open: scoring exps with no open role:builder bead tagged [E<n>] are skipped (tools/lab.py ~line 414, RFC 2026-11-07-referee-only-exps-hold-slots accepted). The brief's count does not apply this rule.

**Why:** 11-09 PLAN almost opened another diagnose or stopped a scoring exp to "free a slot" (E466→E467); the rule was already in code.

**How to apply:** after a diagnose STOP/GO, open the follow-up core exp directly with a no-job step 1 gate; don't add builder beads to scoring exps unless needed (that makes them count again). See [[plan-diag-done-carry-directive-new-exp]].
