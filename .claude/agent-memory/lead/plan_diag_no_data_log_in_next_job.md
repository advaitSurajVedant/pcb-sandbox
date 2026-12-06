---
name: plan-diag-no-data-log-in-next-job
description: Offline diag returns NO-DATA (missing log line) → extend once, add flag-gated logging-only capture to the next scheduled job, separate deferred read bead
metadata:
  type: project
---
E588 (12-06) asked whether early opens rank layouts like final opens; stored runs had per-round fr_unrouted but no seconds (3 rounds in ~382 s, so per-round t_s can't reach the 60 s cut). Fix: +3 budget (logging + read; one extension, size it fully), Freerouting per-pass opens with t_s from ROUTER start behind an env flag, default off, try/except, captured in E589's 24-layout job.
**Why:** the next job was the only cheap source of timed data; a builder idle until 14:20 anyway.
**How to apply:** while a Referee confirm runs, a router/ change must be flag-gated, shown not imported/active in the running job, and tested on a saved log, never a live route. The main job's launch bead must not wait on the logging bead (launch without flag if not done). Note in STATUS when a branch needs the side word that lands after the main word.
