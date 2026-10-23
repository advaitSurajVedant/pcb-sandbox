---
name: plan-switch-preroute-plan-pass-on-all-starters-first
description: PLAN for an opt-in switch whose pre-route plan runs on every board (and takes its time from the routing budget) → spec a plan-only pass on all starters first, then route only acted boards + fast controls
metadata:
  type: feedback
---
When a router switch runs a planning stage before routing on every board (e.g. --detour-pour's pcbnew plan with an A*
cap), its fast loop should not be "target + N clean boards incl. the slowest". Spec call 1 = the plan alone (no routing)
on every suite starter: which boards it acts on (routing changes there) and its wall time where it plans nothing (that
time is cut from v40's budget). Pre-rule: plan time <= 5 s on every champion-clean not-acted board, else lower the
plan's cap; more than 3 clean boards acted = register nothing. Then route only target(s), acted boards and 2 controls
with stored runtime_s < 450 s; slow acted boards alone per call; > 560 s = "unchecked, the screen decides".

**Why:** pcb-r0xj step 2 (PLAN c20261023-122250-c1): the supervisor showed the planned 2 slowest clean boards run
577-587 s under v40, so 7 boards at 600 s in one foreground call (600 s Bash cap) would be cut, and background work dies
at step end. A not-acted board's only change is the plan's time (v38 lost Horticulture to a 30 s budget cut), so
measuring that time answers the slow boards without routing them. Also an absolute "ends within 560 s" guard fails
boards v40 itself runs past 560 s: guard "<= 590 s" (harness kills at 600) instead.

**How to apply:** any switch with a per-board pre-route stage; put the acted list in the screen's report.
Related: [[plan-optin-switch-must-be-inert-where-it-acts-on-nothing]], [[plan-fast-loop-split-route-and-score-calls]].
