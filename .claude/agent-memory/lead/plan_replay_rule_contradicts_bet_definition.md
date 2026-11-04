---
name: plan-replay-rule-contradicts-bet-definition
description: E346 replay gate missed (.362 vs .40) mostly because the replay itself dropped designer paths with 2+ vias, a rule the core bet's definition forbids; grep replay/lay reject rules against the bet before setting a replay gate
metadata:
  type: feedback
---
A replay gate can fail on a rule of the replay harness, not of the plan under test. E346 (11-04): arm P kept .362 of the designer's side-by-side mm (gate .40); the top named loss, 7207 mm, was `fail("multivia")` in e340_replay_lay.py (any designer path with more than one via dropped), while the core bet says a bundle may change layer as often as it needs.

**Why:** the gate then measures the harness's limits, and a miss reads as "the plan fails" when the harness forbade the plan's own move. Cost one extra step (budget +1).

**How to apply:** before speccing a replay/oracle gate, `rg -n 'fail\(' <replay file>` and list each reject reason; any reason that contradicts the bet's definition (vias per path, groups of 1, pad pairs) is lifted behind an env flag in the same step. Related: [[plan-grid-rejects-designer-paths-recurring]], [[plan-oracle-fails-on-lay-move-learning-to-lay]].
