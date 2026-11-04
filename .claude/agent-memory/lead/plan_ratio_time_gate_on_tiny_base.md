---
name: plan-ratio-time-gate-on-tiny-base
description: A "<= 3x baseline" time gate set on 17-65 s lays blocked a fine grid worth minutes (E356 SW1 97-279 s); state time gates in absolute seconds vs the board budget
metadata:
  type: feedback
---
Set time gates in absolute seconds per board next to the board's routing budget, not as a ratio of a tiny baseline.
**Why:** E356 fine grid (SW1) raised coverage on 5/5 boards (+.500 summed) but failed "lay <= 3x SF" (lays of 17-65 s); a window workaround (SL) kept only 42% of the gain. Time plan 8.2 says time is not frozen. Restated as <= 600 s/board at budget +1 (11-04).
**How to apply:** when writing a check, give time as "<= N s per board"; if a ratio gate fails while absolute time is small, restate with reason before building a speed workaround.
