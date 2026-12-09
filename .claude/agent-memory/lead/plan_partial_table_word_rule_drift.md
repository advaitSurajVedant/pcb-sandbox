---
name: plan-partial-table-word-rule-drift
description: Builder's table script printed a word on partial rows and its rule differed from the registered check (E604 COSTS-OPENS with 0 dearer rows; Control left out of vote)
metadata:
  type: feedback
---
Before a job exits, diff the builder's word code against `lab.py exp show E<n>` "check" line by line, and require WORD-PENDING until every voting row exists.

**Why:** E604 (12-09) table_partial.md printed COSTS-OPENS from c50 rows only; script voted 3 boards not 4 and used "no clean row anywhere" instead of "unclean on >=3 of 4 boards". The control row (P8000 c50) also differed from the stored record (1 open v clean), so dearer rows must compare with the same-job control.

**How to apply:** at the first PLAN with a partial table, rg the word lines in the script; fix in the same offline step as other pre-exit checks (bead description, not notes).
