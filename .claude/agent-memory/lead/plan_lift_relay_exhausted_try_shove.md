---
name: plan-lift-relay-exhausted-try-shove
description: Lift-and-relay open repair capped at 4/10 (E401-E420; lifted power net loses own conns) → shove blocker segments with ends kept (E421); compute s1∪s2 union before a hybrid
metadata:
  type: project
---
E420 (11-07): lifting blocker copper and relaying it closed 3/10 (16 mm window) and 2/10 (whole board), union 4/10 vs line 5. Every undone rung lost 1-6 of the lifted power net's own connections; the builder's "dangling via" cause was his wording, not data.

**Why:** a "small window first, whole-board fallback" hybrid would only reach the union (4), a known fail; the lift-relay line E401-E420 is exhausted for open repair.

**How to apply:** before speccing a hybrid of two failed arms, compute their union against the gate. Next D015 carrier is E421 shove (never remove copper). Also: the target's miss count was wrong (wrote 7, really 6) because I didn't recount closed-per-step before exp new — count the list first.
