---
name: plan-promised-measure-already-in-records
description: A measure promised in last PLAN's STATUS (core capacity fit + via rows) was already answered by E236/E382/E337; exp similar before opening it
metadata:
  type: feedback
---
Before opening a measure the previous PLAN promised, run `lab.py exp similar` and read the top lessons: the 11-15 core go/no-go measure (designer bundles fit coarse capacity, layer change in via rows) was E236 (fits, 1 of 993 edges over) + E382 (designer rows) already, and E337 (lay given designer plan 0.184 < no plan 0.252) decides it.

**Why:** a promise written in STATUS without a similar-check would have spent a builder step on a duplicate (cycle 20261115-085256-c1).
**How to apply:** when STATUS Next says "next PLAN opens X", check similar first; if answered, rewrite the line with the old numbers and leave the slot empty with a stated reason. Related: [[plan-lesson-suggestion-already-tested]].
