title: Raise the referee turn cap from 60 to 80 in tools/cycle.py
author: supervisor
status: accepted
problem: The referee's standard work no longer fits in 60 turns. The step hits the cap after it has already
  finished, so the driver records error_max_turns and wakes the supervisor for nothing.
  - registry/tokens.jsonl, the last 8 referee steps on 2026-10-08: 45, 61, 61, 38, 50, 61, 33, 61 turns. 4 of the 8
    ended at the cap with error_max_turns.
  - Cycle 20261008-170630-c1 (pcb-eci, playbook score-candidate-release): 50 commands plus edits. The step did a
    canary check, the score job (21.5 min, waited on in-step), the publish, a report-only notes job, the baseline
    rename, the champions.json update, a pytest run, `bd close` and the handoff. It was cut off at
    `tools/pb.py --help`, after all of the work was done. Cycles 20261008-131356 (pcb-zxo) and 140149 (pcb-9dk)
    ended the same way. Only 155705 (pcb-2rk) was cut off before the work was done.
  - Every one of these costs a supervisor run (about $0.4-0.8) that ends in "continue, nothing fixed". RFC
    turn-cap-only-when-unfinished does not cover them, because their subtype is error_max_turns, not success.
proposal: tools/cycle.py line 65:
    -MAX_TURNS = {"lead": 40, "referee": 60, "builder": 60, "supervisor": 30}
    +MAX_TURNS = {"lead": 40, "referee": 80, "builder": 60, "supervisor": 30}
  BUDGET_USD stays the same (referee 8). The capped steps used about 3.3M cache-read tokens, which is well under that.
expected effect: Tiers: none. Tokens: a referee step that really needs 61-80 turns costs about $1-2 more. The
  supervisor runs it saves (about 1 in 2 referee steps today) roughly cancel that out. Risk: a runaway
  investigation can now spend 20 more turns before it stops. The $8 budget cap and the lead's REVIEW still limit it.
verify: Over the next 5 referee steps, none ends with error_max_turns. A step that does reach 80 turns is a real
  scope problem, and the supervisor splits its bead.
rollback: Set referee back to 60 on the same line.
decision: accepted by the human on 2026-10-08
