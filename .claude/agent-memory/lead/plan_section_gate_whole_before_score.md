---
name: plan-section-gate-whole-before-score
description: Section-score gates must check the square is whole (opens <= base, same nets) and 0 new DRC before score; score rose with a lost connection (E407 w0)
metadata:
  type: feedback
---
Gate any section re-route lexicographically: square whole first (KiCad opens no more than the untouched board's, same nets), then 0 new DRC, then section score as tie-break only.

**Why:** E407 w0 section score rose .108 -> .181 while the square had one more open than before the lift (finisher laid nothing). Same failure as E385 (emptied window scored higher). A score-only gate would pass a square that drops connections.

**How to apply:** every D015 / section experiment's --check and bead done-when; E409 is written this way. Related: [[plan-section-score-rewards-empty-window]].
