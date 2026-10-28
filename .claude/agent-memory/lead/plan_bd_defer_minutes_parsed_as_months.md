---
name: plan-bd-defer-minutes-parsed-as-months
description: bd update --defer "+135m" deferred a task to 2038 (m = months); ISO "2026-10-29T01:00" is refused; use +Nh and read defer_until back
metadata:
  type: feedback
---
`bd update <id> --defer +135m` set defer_until 2038-01-28 (m = months, not minutes); `--defer 2026-10-29T01:00` is refused (no time part). Use `--defer +2h` (hours) and read `defer_until` back with `bd show <id> --json` every time (E197 pcb-xmz1, 2026-10-28).

**Why:** a task deferred by years never becomes ready; the driver idles or the step is lost silently.
**How to apply:** for "defer to job end" pick the whole hours from `date -u` to the end Z time, `--defer +Nh`, then verify. Related: [[plan-check-defer-time-utc-vs-local]].
