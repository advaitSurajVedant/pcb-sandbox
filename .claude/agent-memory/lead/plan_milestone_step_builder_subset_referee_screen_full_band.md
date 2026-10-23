---
name: plan-milestone-step-builder-subset-referee-screen-full-band
description: PLAN of a milestone step whose full-band check costs more than a builder step: builder fixes + runs only the boards it ran before, registers; the Referee's screen is the full-band check
metadata:
  type: feedback
---
When a milestone step (bundle core M1, 2026-10-23) asks "all small + medium boards" and the champion alone needs
more wall time on them than a builder step can hold (39 boards, v40 ~1900 s per run, size from the stored e11 rows'
runtime_s by band via scoreboard/tools/e9_tables.manifest), spec: fixes first, end to end only on the boards the
builder already ran (foreground calls sized under 600 s each), register the version if none of the champion's clean
boards among them is lost, and let the Referee's screen (not measuring) read the milestone on the full band.
**Why:** step 2 hit the turn cap trying everything at once; the screen runs every board anyway.
**How to apply:** also read the router entry point before speccing a time cap: a declared share constant may not
be enforced (CORE_SHARE 0.25 was unused; AVR core 171 s). Keep deferred items counted ("found") with a reason so a
share metric stays honest. See [[plan-milestone-metric-needs-router-summary-line-and-read-kit]].
