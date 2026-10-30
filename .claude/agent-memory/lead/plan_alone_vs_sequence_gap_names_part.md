---
name: plan-alone-vs-sequence-gap-names-part
description: When an ALONE vs SEQUENCE split shows the loss is between buses (E243 DE 34 alone / 15 seq), stop a fix that only acts alone even if its stop line missed by 1
metadata:
  type: feedback
---

E243 (10-30): stop line "DE ALONE >= 35 → stop" missed by 1 (34), so the check said build matched lanes. But the
SEQUENCE bar (30) could not be met by a fix that only raises ALONE (worth <= 10; seq 15). Stopped it and opened E244:
per-lost-connection blocker class (CROSS / SHARE / WANDER), fix the largest only.

**Why:** a stop line written before the numbers can miss by 1 while the per-part split makes the bar unreachable;
building it spends a step on a sure NO-GO.
**How to apply:** when a split measurement lands within 1-2 of a stop line, check whether the remaining fix can reach
the GO bar arithmetically (ceiling = alone count, loss = alone - seq). If not, stop with both numbers and target the
larger loss. Write future checks as "fix X only if seq loss < alone loss". Related: [[plan-six-part-blame-chain-measure-alone-first]].
