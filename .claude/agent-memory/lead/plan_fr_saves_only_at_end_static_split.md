---
name: plan-fr-saves-only-at-end-static-split
description: Freerouting writes its .ses only at job end/job_timeout; dynamic mid-run stops lose all work, so time shifts must be fixed shares set before launch (E535 -> E536)
metadata:
  type: project
---
Freerouting CLI has no stop-after-pass; SIGTERM mid-run writes no session file (E535, 74Logic, 11-13). Only -mp and job_timeout, both fixed at start.
**Why:** E535's "stop FR when a pass closes few" was NO-BUILD after I had specced it as a dynamic rule.
**How to apply:** any time-reallocation away from FR = static job_timeout share chosen from a stored pass table (E534), with a budget predicate fixed before start; check e190 reserve is min(600, 6% budget) and whether fallback eats freed time. bd --defer "YYYY-MM-DD HH:MM" misparses (stored a past time) → pass ISO with Z and verify. See [[plan-time-arm-check-ceiling-first]].
