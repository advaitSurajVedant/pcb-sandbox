---
name: plan-trim-ledger-cells-by-archiving-script
description: Ledger table cells grow to 4 KB from appended addenda; trim them at a quiet PLAN with a script that archives the old cells word for word in Notes per line
metadata:
  type: feedback
---
At PLAN c20261015-014951 (nothing scored) the fr-keepout and placement rows of comms/plans/methods.md were 3.7 and
4.4 KB, because every PLAN/REVIEW appended to the "next" cell. Every agent's session briefing and the dashboard
show that table, so the size is paid on every step.

**Why:** the table is read by all roles each step; details belong in Notes per line (the ledger's own rule).
**How to apply:** at a PLAN with no scores, run a small script (runs/lead/trim_ledger_014951.py is the pattern):
replace the since-gain, builder-steps, best and next cells with one-sentence forms (current state + the very next
step + "Details: Notes per line, <line>"), and insert the old cells verbatim as one bullet under that line's
"### <line>" heading. At REVIEW, edit the cell in place instead of appending addenda.
Related: [[planning-rules]].
