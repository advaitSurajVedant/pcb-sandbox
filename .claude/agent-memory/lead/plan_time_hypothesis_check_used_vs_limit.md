---
name: plan-time-hypothesis-check-used-vs-limit
description: For a "stage limit too short" hypothesis, compare the stage's seconds used with its limit in the rows before reading opens (E439 120ch quit 93 of 438 s)
metadata:
  type: feedback
---
When a diagnose asks whether a stage lost because its time limit was short, first compare the stage's own time used with the limit the launcher set (rg the launcher for `*_limit_s*`, rows for `stage1_s`). E439: 120-channel stage 1 had 438 s, quit at 93 s with the same 7 of 73 routed as E428 — time was never the lever; karabas routed 57/57 in 9.7 s, then crossing nets failed (67 vs 18).

**Why:** a raw opens comparison can't tell "needed more time" from "quit on no progress" or "won and hurt the next stage".
**How to apply:** at PLAN, stop the exp from rows yourself, then open a per-open-reason diagnose (E449) for the directive so it keeps a carrier. See [[plan-read-finished-rows-stop-diag-myself]].
