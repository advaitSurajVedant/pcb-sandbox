---
name: plan-job-eta-from-row-times
description: Builder's job ETA was 6 h off (E589 "14:00" real ~20:30) and its logging switch wrote empty files; check row mtimes and one log file size mid-job
metadata:
  type: feedback
---
A builder's job ETA can be far off, and a logging-only switch can silently write nothing. E589 (12-06): "24 layouts, ~3-4 h, done 14:00" but rows ran one at a time (bobc 13.5 min, ExG 33 min) -> ~20:30; its --passlog wrote fr_raw.log of 1 byte on every row because router/passlog.py looked for freerouting*.log in the work dir after the route and the pinned router leaves none (shared runs/freerouting/freerouting.log stopped at 10:17).

**Why:** two PLANs and an ops round waited on "14:00" and on E588 data that could never arrive; E588 was already extended once, so it had to stop (successor E590 captures at the call).

**How to apply:** at the first PLAN after a long job launches, `ls -la --time-style=+%H:%M` the per-row outputs to get the real row time and recompute the ETA; `wc -c` one row's new log file. Empty log -> stop/redo the dependent experiment now and give the builder that fix while the job runs (not idle). Related: [[plan-diag-no-data-log-in-next-job]], [[plan-builder-idles-on-running-smoke]].
