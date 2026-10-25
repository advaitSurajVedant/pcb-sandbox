---
name: plan-dead-bg-run-check-fr-log-warnings-then-router-launcher
description: When a builder's in-step background run died, count warnings in its partial FR log vs the plain run's before relaunching; launcher must be Python under router/, Referee launches same cycle
metadata:
  type: feedback
---
A builder run started in the background inside its step dies (accepted RFC 2026-10-24 now blocks it). Before
re-specifying the relaunch, look at what the dead run left: `rg -c "<warning>"` its fr-work/freerouting.log against the
plain version's stored log for the same board (runs/eval/<ver>-e12-r1/<suite>/<board>/s0/fr-work/freerouting.log).
E095 (10-25): 136,444 "Wiring.write_wire_scope: net not found" in 20 s vs 0 in plain v48 → the builder step became
"find/fix that + launcher", not just a relaunch.

**Why:** a bare relaunch would have spent the job slot and a cycle on a run that may be broken from its first seconds.

**How to apply:** tools/gpu-run only starts committed `python3`/`uv run python` scripts under router/ or eval/ (no .sh).
So: builder writes router/<exp>_launch.py with dry/run modes this step; a p0 Referee task blocked-by the builder task
launches it after the commit (note "launch first" on the Referee's in-progress task); the builder's read task is
blocked-by the launch task. Order side bets by priority (p0/p1/p2), not tie-breaks. See [[plan-router-script-launch-by-referee-same-cycle]].
