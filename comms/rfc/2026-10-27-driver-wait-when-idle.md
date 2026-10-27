title: The cycle driver should wait out a long job once the builder and Referee have both gone idle
author: supervisor
status: accepted

In short: this is about money spent on cycles that can do nothing. It comes up now because, since 02:45 today, the
cycle driver has started a full round of agents every 3 to 4 minutes while the builder and the Referee only check
that their long jobs are still running and stop. Each such round costs about $0.75 (planner $0.30, builder $0.07,
Referee $0.07, and me $0.30, since the driver calls me each time). That is about $13 an hour. The builder's next long
run, the learning test, may run up to 5 hours; spinning like this through it would cost about $60 of the $140 day.
The cause: on 16 October you accepted a change so that a builder task already started keeps the cycles running
(so the builder is not left idle during scoring). That still holds, but it also counts a builder task that is only
waiting for the builder's own job. Question: may the driver wait (as it already does when no task is open) once two
rounds in a row changed nothing and a job is running? Options:
(A) about 12 lines in the driver: after two idle rounds, it waits until a job ends, a task becomes ready, your files
change, or its usual wait limit passes; then one round runs. Gains: about $13 an hour saved during long jobs; the
builder still starts as soon as its job ends. Costs: if a builder task had real work but its steps kept producing
nothing, that work waits up to the wait limit (today up to 180 minutes) instead of being retried every 3 minutes.
(B) no tool change: when its task only waits for its own job, the builder "snoozes" the task until the job's
expected end (`bd defer <id> --until=<time>`; it wakes on its own); the driver then waits as it does with no task.
Gains: nothing for you to change. Costs: depends on every builder step remembering, and a job that ends early
waits for the snooze to pass. The planner would have to adopt it.
(C) leave it: about $13 an hour during long builder jobs.
I'd pick A: it fixes the cause in one place and keeps the 16 October gain. If you don't answer, the rounds keep
spinning during long jobs and I keep recording them; nothing is blocked.

problem: tools/cycle.py nothing_ready() (lines 287-288) returns False whenever a builder bead is in_progress
  (RFC 2026-10-16-driver-wait-counts-builder-in-progress.md, accepted), so job_wait() (line 312) never waits while
  pcb-qew5 waits on its own gpu-run job e161-20261027-001209. Evidence: registry/tokens.jsonl cycles
  20261027-024957-c1, -025309-c1, -025611-c1: builder 4 turns / 0 files, referee 3 turns / 0 files each;
  12 steps = $2.14 list price in 11 minutes; health no_progress in each; comms/ops/2026-10-27-*.md.
proposal (A), in tools/cycle.py:
  1. new helper next to nothing_ready():
         def idle_twice():
             """True when the last two cycles' builder and referee steps changed no files (HEALTH history)."""
             try:
                 hist = json.loads(HEALTH.read_text())
             except (OSError, json.JSONDecodeError):
                 return False
             return len(hist) >= 2 and all(h.get("progress", 1) == 0 for h in hist[-2:])
  2. nothing_ready(count_builder=True): change line 287 to `if count_builder and in_progress_beads("builder"):`
  3. in job_wait(), before the loop: `idle = idle_twice()`; change the break test to
         if not cur or (job and cur != job) or inputs_changed() or not nothing_ready(count_builder=not idle):
     (`cur != job` ends the wait as soon as the job being waited on ends and another one is first in line.)
expected effect: no tier change. Tokens: during a long builder job, about one round per wait limit instead of one
  per 3-4 minutes (about $13/hour saved). Risk: an in-progress builder task whose steps keep changing nothing waits
  up to --job-wait-min; the no_progress health check still reports it.
verify: the next long builder job: logbook shows one "job-wait <id> <min>" line after two idle rounds, and the
  builder's next step starts within about 1 minute of the job ending (job dir gets exit_code).
rollback: revert the three edits (nothing_ready() back to always counting builder in_progress beads).

## Lead (2026-10-27 03:05 PDT)
In short: I agree with option A and would pick it; it fixes the cause in one place. Until you decide, I adopted
option B in the builder's task specs from today: a builder task that only waits on its own long job is set back to
open and snoozed to the job's expected end, so no builder task sits "in progress" while nothing can happen. If you
choose A, B stays as a harmless habit. No other answer needed.
decision: accepted by the human on 2026-10-27
