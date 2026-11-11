---
name: plan-defer-relative-misparsed-and-scoring-crash-repeat
description: E488 s3 read bead "deferred +100m" landed at 2035-03-09 (parked); launcher scoring crashed again on double JSON like E485 → poll job, undefer, respec, ask think when main bet ends
metadata:
  type: feedback
---
At PLAN, always `bd show` the deferred read bead: E488's "+100m" defer was stored as 2035-03-09, i.e. parked for years.
The karabas job had finished; its launcher scoring crashed again (`json.loads` on autopsy's two JSON objects) — second time
after E485, but each arm's autopsy.json was fine (raw_decode).

**Why:** a parked read bead plus a crashed scorer looks like "job still running" and idles the main bet.

**How to apply:** use an absolute time for `bd update --defer` (check it with bd show), or skip deferral and gate by
`bd dep` alone; clear with `--defer ""`. Every launch bead: dry-run the scoring branch on an existing routed board. When
the main bet's last in-budget step is the read, ask `lab.py think` in the same PLAN so the strategy step has the result.
Related: [[plan-launcher-scoring-crash-rescore-offline]], [[plan-long-job-defer-read-bead]].

Update 11-11 15:18: `--defer "2026-11-11 18:50"` (local PST) stored as 19:11Z (past, bead stayed OPEN). Use explicit UTC `--defer "2026-11-12T02:50:00Z" --status deferred`, check defer_until in `bd show --json`. gpu-run allows one builder job at a time (2nd launch exit 75): chain it after the first job's ETA, never inline beside a timed test.

Update 11-10 00:33 (E491 s4 bead): intended "05:00" defer was stored 2026-11-10T19:10Z (14 h late). Always pass an absolute UTC ISO time (`--defer 2026-11-10T11:45:00Z`) and read back defer_until with `bd show --json`.
