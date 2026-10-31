---
name: plan-bd-defer-minutes-are-months
description: bd defer --until "+22m" means 22 MONTHS (pcb-fid5 deferred to 2028, E253 10-30); bd has no minute unit and ignores clock times in dates
metadata:
  type: feedback
---

Never spec `bd defer --until +Nm` in a bead: bd reads `m` as months (pcb-fid5, E253 main bet, went to 2028-08-30 on 10-30).
"+900s", "+14min" are refused; "2026-10-30 17:52" or a UTC date drops the time and lands in the past (task becomes ready at once).
Only `+1h` (or longer) and day words work.

**Why:** the main-bet task would have sat hidden until 2028 while its job ended; I only caught it via `bd show` (Deferred: 2028-08-30).

**How to apply:** for a job ending in under ~1 h, leave the task OPEN and tell the builder to poll --status first and do useful measurement while it runs; use `--until +1h` only when the job has over an hour left. At each PLAN, `bd show` any deferred main-bet task and check its Deferred date. See [[plan-deferred-reads-job-ended-early]].
