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

Builder case (2026-10-23, pcb-bcvs core step 2: error_max_turns 61/60, commit "[builder][error] no summary", no
handoff, no bead note): count it as a line step (protected count +1, partial); `git show --stat` + the step's work
dir (log JSON line, drc.json) give an informational read; the next step's note puts the unmet done-when FIRST, sizes
foreground calls from the champion's stored runtime_s on the same boards (288 s on 10), and sets "handoff by turn 45".
