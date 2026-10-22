---
name: plan-repeat-lost-board-stage-compare-before-confirm
description: Before a confirm, a board lost in every recent screen (but clean in the bar's runs) → compare its per-stage counts in stored candidate.log across bar and candidate runs; a stage that opens it = fix version whose screen replaces the confirm
metadata:
  type: feedback
---
When a screen word is GAIN but one bar-every-run board was lost in that screen and the previous ones (Horticulture: v38, v39, v40 lost, v37 3/3 clean), the confirm will most likely fail program.md's "no board clean in every run made unclean". Before ordering the confirm, read that board's last `{"router"...}` line in each stored run's s0/candidate.log (budget_s, fr_final, reroute/fallback after, dangling deleted, retry_final) — one small script.

**Why:** PLAN c20261022-100351-c1: Freerouting identical in all 6 runs, fallback reached 0 opens in v37/v39/v40, then the dangling cleanup deleted 21 tracks (v37: 0/9/9) and left 1-3 opens. "Spread" (pcb-f1t0) was upstream, but the stage that turned it into a loss was ours and guardable.

Follow-up (PLAN c20261022-150204-c1): v42's cleanup guard never fired (0 cleanup rounds at 532/565 s), so the stage reading was incomplete: time spent by an added stage BEFORE the main route (v40's pour: tried 2, kept []) is the likelier cause. With a 0-of-8 vs 3-of-3 record, a pre-ruled "same path = spread" must require equal Freerouting input hash, args and per-stage seconds, not just equal counts.

**How to apply:** spec a one-step builder fix (opt-in flag, inert where it does nothing) and pre-rule in the Referee's task: if the fix version is in pending.txt at its step, launch its screen instead of the parent's r2+r3; else the parent's confirm at once. See [[plan-superset-version-screen-replaces-parent-confirm]].
