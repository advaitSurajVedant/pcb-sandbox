---
name: review-turn-cap-from-tokens-and-split-up-front
description: REVIEW: read each step's turns from registry/tokens.jsonl (cap = MAX_TURNS in tools/cycle.py, referee 80); after repeated overruns, split the next step up front in the bead note
metadata:
  type: feedback
---
A step's turn count is the `turns` field of its line in registry/tokens.jsonl (`tail -2 ... | cut -c1-400`;
tool_calls is not there). The cap check is tools/cycle.py assess(): turns >= MAX_TURNS[role] with an in-progress
bead is a turn_cap problem for the supervisor even when subtype is success.

**Why:** 2026-10-14 the Referee ran 101, 82, 110 turns on three e9 steps in a row; my "stop by ~65" notes did not hold.
**How to apply:** at REVIEW, when a Referee step overruns, write the split of its NEXT step into the bead note myself
(name 2-i / 2-ii contents), plus any rulings its handoff left to me, so PLAN only confirms. See [[planning-rules]].
