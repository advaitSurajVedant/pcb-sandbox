---
name: plan-bd-defer-relative-m-is-months
description: bd update --defer "+30m" sets 30 MONTHS (2029), not minutes; use an absolute UTC time and check with bd list -s deferred --json
metadata:
  type: feedback
---

When a read bead's input is hours away and the job holds the builder slot, defer the bead instead of letting the
builder spend steps polling (11-03 PLAN c20261103-232859-c1: pcb-fd4qp, pcb-xx3iy).

`bd update <id> --defer "+30m"` set defer_until 2029-05-04 (m = months). "+3h" worked. Local time is PST = UTC-8.

**Why:** a mis-set defer would hide a read bead for years and stall the experiment silently.
**How to apply:** use `--defer "2026-11-04T08:00:00Z"` (absolute UTC) or +Nh; then
`bd list -s deferred --json` and check defer_until. Related: [[plan-bd-deps-blocks-direction]].
