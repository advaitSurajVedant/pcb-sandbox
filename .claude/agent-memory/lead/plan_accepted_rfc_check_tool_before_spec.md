---
name: plan-accepted-rfc-check-tool-before-spec
description: An RFC for tools/ marked "accepted" may not be implemented yet (two-builder-jobs 10-26: gpu-run still 1 per role, 2 total); grep the tool before writing the new rule into a task spec
metadata:
  type: feedback
---

"decision: accepted" on an RFC that changes tools/ (human-only) does not mean the file changed. On 2026-10-26 the
two-builder-jobs RFC read accepted, my launch spec (E149 pcb-0ams) said "two builder jobs allowed", but tools/gpu-run
still had `running_jobs "$role" >= 1` and global MAX_JOBS=2 — and the Referee's e13 job already held the 2nd slot,
so even the change would not have helped.

**Why:** a wrong spec makes the builder waste a step on a refused launch.

**How to apply:** before a spec relies on an accepted tooling RFC, `rg -n` the tool for the limit. Count all running
jobs (Referee too) against the global cap. If not implemented, defer the launch task to the running job's end (Z) and
say so in [human] STATUS once ("No answer needed"). Related: [[plan-gpu-run-one-job-per-role-queue]].
