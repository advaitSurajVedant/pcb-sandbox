---
name: plan-strategy-request-silent-stall-rfc
description: A lab.py think request that never runs (8 h, no STATE/strategy-fallback.json) is a driver stall: RFC with a deadline, then decide myself
metadata:
  type: feedback
---
A strategy request (lab.py think, 11-10 00:05) sat 8 lead steps with no STRATEGY prompt and no STATE/strategy-fallback.json; I wrote "No answer needed" in STATUS for 7 steps, which hides the stall.
**Why:** the driver that turns lab/strategy.jsonl into "lead:PLAN@<model>" is outside tools/ (cycle.py only runs it when given); the owner won't act on a line marked "no answer needed"; the core slot stayed empty.
**How to apply:** after ~2 PLANs without the strategy step, check STATE/strategy-fallback.json, then write an RFC with a plain question (fix driver / decide without it) and a default deadline (2 more PLANs, then write the strategy note myself). See [[plan-main-bet-ended-diag-before-strategy]].
