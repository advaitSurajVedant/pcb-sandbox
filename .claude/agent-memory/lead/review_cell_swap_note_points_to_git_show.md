---
name: review-cell-swap-note-points-to-git-show
description: When swapping ledger cells, the Notes-per-line entry can point to `git show <HEAD>:comms/plans/methods.md` instead of copying old cells; and a spec-field deviation that can't flip the decision rule needs only a bound, not a redo
metadata:
  type: feedback
---
Ledger cell swaps: write the per-line note as "old cell word for word: `git show <HEAD before edit>:comms/plans/methods.md`, table row X" instead of pasting 1-4 KB of old cells.
**Why:** methods.md reached 420 KB (2026-10-15) because every swap pasted the old cells; HEAD's committed copy is already word for word.
**How to apply:** take the hash from `git log -1` at the start of the REVIEW/PLAN (the driver commits each step).
Scripted swap (python, row.split(' | ')): the LAST cell carries the row's closing " |"; replacing it drops the pipe,
so re-append " |" and check `L[n].endswith(' |')` (2026-10-15 c214944). Cells: 2 since gain, 3 steps, 5 next.

Spec field deviations (e.g. builder used KiCad's unconnected list where the spec named suite_nets - made): bound the
decision rule's worst case on the difference (PLACER 2 vs 60 others, diff 2 rows) and accept the close if it can't
flip; note the deviation in the ledger and repeat the field in the next spec. Related: [[review-compare-counts-from-same-stage-field]].
