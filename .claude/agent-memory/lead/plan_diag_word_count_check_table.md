---
name: plan-diag-word-count-check-table
description: Builder's diagnose word quoted a count ("4 of 5") the table contradicted (6 rows) — count table rows before pasting a word's numbers into an exp stop lesson (E600, 12-08)
metadata:
  type: feedback
---
Before `lab.py exp stop --lesson` on a diagnose word, count the table's rows yourself; don't paste the builder's numbers.
**Why:** E600 lesson said "4 of our 5 failures touch J1"; runs/e600/table.md had 6 USB-C rows (4 of 6). A stopped lesson can't be amended; correction had to go in STATUS + handoff.
**How to apply:** one-line python/grep count per board on the table before writing the lesson; if a branch is "weak" (same part, other net), add the flip condition to the next job's table spec. See [[plan-diag-word-by-margin-think-pending]].
