---
name: plan-lone-net-routes-check-last-stage
description: When open nets route alone in seconds (E434: 17/19 Aleste via-class), read what v63's last lay-alone stage did with them before a "lay first" exp
metadata:
  type: feedback
---
E434 s1: 17 of 19 Aleste via-class nets route alone, 0 vias, 3-5 s; fixed-copper FR arm unmeasurable (DSN 1438 unrouted). Builder named "ordering" from the arm that didn't run.
**Why:** v63 already has a last stage that lays each open alone on the final copper (keep if DRC/shorts don't rise); autopsy finds a via path with blockers []; E094 said order isn't Aleste's limit.
**How to apply:** extend the diagnose by 1 to read that stage's per-open record (tried / found / dropped why / clock) before any order experiment. See [[plan-fr-zero-vias-on-via-class]].
