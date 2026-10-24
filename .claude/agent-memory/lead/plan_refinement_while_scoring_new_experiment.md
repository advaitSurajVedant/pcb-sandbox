---
name: plan-refinement-while-scoring-new-experiment
description: PLAN when an experiment's version is mid-scoring and the next idea is its refinement (v2) - open a new experiment so v1's verdict closes the old one
metadata:
  type: feedback
---
When experiment E<n> is "scoring" (its v1 job running, verdict = closes E<n>) and the next builder step is a refinement
that would register v2, open a NEW experiment for v2 (--why-new: what v1 gives up on), not a spare step of E<n>.
Pre-create the v2 Referee task blocked-by the builder task, "after the v1 job ends" (one job per role), and
--append-notes on the v1 scoring task: "write E<n>'s verdict as planned; v2 is scored in its own task".

**Why:** lab.py's verdict closes the experiment; a v2 registered under a closing experiment has no record to land in,
and holding v1's verdict for v2's ~7 h job delays the owner's evidence. (E066 v1 r1 46 vs 45 -> E067 push chain, 10-24.)

**How to apply:** peek the job's runs/eval/<cand>-r1 summary + each board's own log line (e.g. BUNDLE_FINISH) to pick
the refinement from where v1 acted vs gave up; the case the "clean in every run" rule needs comes first.
Related: [[plan-referee-task-blocked-by-registering-task]]
