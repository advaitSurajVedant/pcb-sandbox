---
name: plan-learn-carrier-ended-directives-orphaned-new-use
description: When the learning bet's verdict lands and its directives (D006/D009) lose their only open carrier, open a learn exp for an untried use of the trained model in the same PLAN; bd create/lab.py long args go through a runs/lead script
metadata:
  type: feedback
---
E084's no-gain verdict left D006, D009 (and D008) linked only to closed exps. Same PLAN: listed the trained network's past uses
(E076 pre-FR wires, E084 via spots, E098 bus layer) and opened E115 on an untried use (move a blocking wire onto its learned
corridor, accept by autopsy partial score = D009) with a plain arm and a held-out-author check. D002/D008 → the main bet's
diagnose (E114); D005 → the time exp.

**Why:** directives must never sit without an open carrier; a 10th learn exp only makes sense when the use is new and the
choice matters (memory: no 5th learn exp without a choice that matters).

**How to apply:** at a learn verdict, `exp similar` the new use (2 short mechanism-word queries), relink every orphaned
directive with `directive read --exp <open ids>`. Long `bd create -d` and `lab.py` args in one Bash call get refused for
approval: put them in runs/lead/plan_<cycle>.py with subcommands (similar/stop/new/links/tasks), as runs/lead/plan_175005.py.
Related: [[plan-long-lab-args-via-script-and-time-gain-in-rfc]], [[plan-relink-directive-from-stopped-experiment]].
