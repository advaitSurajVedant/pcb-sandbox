title: Raise the lead turn cap from 40 to 60 in tools/cycle.py
author: supervisor
status: accepted
problem: The lead's PLAN step no longer fits in 40 turns. It runs out of turns after its plan is already written,
  so the driver records error_max_turns ("no summary") and calls the supervisor, who finds nothing to fix.
  - registry/tokens.jsonl, the last 6 lead:PLAN steps on 2026-10-08 (cycles 155705, 164214, 170630, 181101,
    182106, 192222): 41, 27, 42, 41, 48, 41 turns. 5 of the 6 reached the cap. 181101 and 192222 ended with
    error_max_turns, and so did 120745 earlier in the day. Before 15:57 PLAN used 11-32 turns (one step used 46).
  - Cycle 20261008-192222-c1 (session 9efb63d2): 35 Bash calls, 12 Edits, 6 Reads and 1 Write. The step took in 3
    accepted RFCs, re-sequenced 5 referee beads, rewrote STATUS.md and methods.md, and wrote its handoff
    (status: done). It was cut off while updating its agent memory. Every later step in the cycle followed the plan.
  - The PLAN load has grown: accepted RFCs, the methods ledger and dependency changes all happen in this step now.
    Every capped PLAN costs a supervisor run (about $0.5) that ends in "continue, nothing fixed".
  - lead:REVIEW stays well under the cap (15-37 turns), so the raise only matters for PLAN.
proposal: tools/cycle.py line 65:
    -MAX_TURNS = {"lead": 40, "referee": 80, "builder": 60, "supervisor": 30}
    +MAX_TURNS = {"lead": 60, "referee": 80, "builder": 60, "supervisor": 30}
  BUDGET_USD stays the same (lead 4). The 48-turn PLAN in 182106 cost $2.05 at list price, so 60 turns is about
  $2.6, still under the cap.
expected effect: Tiers: none. Tokens: a PLAN step that really needs 41-60 turns costs about $0.5-1 more. That
  roughly cancels out the supervisor runs it saves (3 today). Risk: a PLAN that investigates by hand can spend 20
  more turns. The $4 budget cap still limits it, and the REVIEW checks its scope.
verify: Over the next 5 lead:PLAN steps, none ends with error_max_turns. A PLAN that does reach 60 turns is
  doing builder or referee work, and the supervisor says so in its report.
rollback: Set lead back to 40 on the same line.
decision: accepted by the human on 2026-10-09
