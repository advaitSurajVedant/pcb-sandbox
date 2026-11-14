---
name: plan-time-arm-check-ceiling-first
description: Before any --lever time experiment, compute the board's budget from eval/PROTOCOL.md §19 (e14 = 6 s/conn, the one pre-approved raise already spent); E534 Aleste 9912 s = ceiling
metadata:
  type: feedback
---
Before planning a time arm, read eval/PROTOCOL.md's budget section (§19, e14) and compute connections x rule. e14 already IS the pre-approved raise (6 s/connection, place+route x2); Aleste 1652 x 6 = 9912 s. More total time = goal-contract change (owner RFC), not a builder arm.

**Why:** 11-13 E534 STILL-FALLING; I nearly planned a "2x budget" arm the contract forbids. The legal time lever is reallocation inside the budget (E535: stop FR on low pass yield, time to fallback/e190).

**How to apply:** a time-lever spec moves time between stages; an external stop of Freerouting needs a forced-stop proof (import = last finished pass) before launch. Under a running job bash/bd calls can take >120 s: wait on the task output, never re-run bd create blind. See [[plan-diag-chain-end-check-board-still-fails]].
