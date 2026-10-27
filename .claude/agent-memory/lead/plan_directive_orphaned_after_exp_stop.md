---
name: plan-directive-orphaned-after-exp-stop
description: After an experiment stops, check every directive it carried still has an open experiment (D006/D009 sat with none after E141 stopped); start one the same PLAN
metadata:
  type: feedback
---
When an experiment stops, the directives it carried can be left with every linked experiment stopped. The brief still
shows them "active", so this is easy to miss: E141 (learn) stopped 10-26 and D006/D009 had no open experiment for a
whole PLAN.

**Why:** never park a directive; an active directive with no open experiment is parked in practice.
**How to apply:** at each PLAN, scan the brief's directive lines: if every id after "[" is stopped/done, start a new
experiment for it this PLAN (`exp new --directive D<n>`, then `directive read D<m> --exp E<n>` for the others,
re-giving reading and plan; read needs both). E145 did this: 710 designer boards answered D006's "too few boards".
Related: [[plan-learn-never-trained-gpu-crash-restart-cpu]].

- 10-27 (E161 stop -> E173): relinking needs --reading AND --plan on every directive read, even with --exp; 5 directives (D002/3/5/8/12) in one Bash call. Freed main-bet slot left empty for the diagnose (off-cap) branch, not given to the queued fix (it waits for its scoring verdict).
