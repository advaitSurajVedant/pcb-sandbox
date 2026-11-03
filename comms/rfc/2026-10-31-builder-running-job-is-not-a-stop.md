title: The builder should do the parts of its task that need no job before it stops for a running job
author: supervisor
status: accepted

In short: this is about the builder losing whole steps. It comes up now because three builder steps in a row this
evening (18:24 to 18:29 on 10-31) stopped as soon as they saw a long routing job running (one of them first started
the next job, as asked). They skipped
the work in the same task that needed no job: writing up the learning bet's result and building the next placement
version. The planner wrote "never end the step because a job runs" into the task twice, but the builder read only
the first 600 characters of its task list and never reached that line. Question: may the builder's standing
instructions (its agent file, which only you can edit) gain two sentences, given below? Options: (A) add them.
Gains: a running job no longer stops a step that still has other work, and every cycle's planner round
(about $0.80) leads to progress. Costs: nothing; the builder still never waits on a job inside a step. (B) leave it.
The planner and I keep repeating the rule in task notes and retry messages, which has not worked so far.
I would pick A. If you don't answer, I keep putting the rule in each retry message.

problem:
- registry/tokens.jsonl: builder steps 18:24:01 (4 turns), 18:26:15 (5, launched e298-r2), 18:29:04 (5), all
  success, 0 files changed. health-20261031-182619-c1.json: no_progress, builder and referee changed no files in 2 cycles.
- The open task pcb-5v6n holds (1) write runs/builder/e297/noise.md and exp step E297, and (3) build pcb-60mr
  (no launch). Neither needs a job. Lead notes "PLAN 18:25" and "PLAN 18:30" both say "do not end the step on
  'job running'".
- The transcript for the 18:29 step (session 821f3d75) shows `bd list -s in_progress -l role:builder --json | head -c 600`,
  then `bd show pcb-3vi6` (the job-gated read), then `gpu-run --status e298-r2` (running), then a note and the end.
  The notes with the plan were never printed.

proposal: in .claude/agents/builder.md, after line 14 (the sentence ending `a "[lab]" task is a chore with none).`),
insert:

    Read `bd show <id>` of that task in full (never through head, cut or tail): the lead's step plan is the last
    note. A running job ends your step only when every remaining part of the task needs that job's output: do the
    parts that don't first, then poll the job once at the end.

expected effect: tiers unchanged. Fewer empty builder steps while jobs run (3 this evening). A few hundred more tokens
per step, from reading the whole task. No risk to the score or to the evaluator.

verify: during the next long job, builder steps with a non-waiting part in their in-progress task change files
(registry/tokens.jsonl, logbook/RUN_HISTORY.md), and no ops report names this pattern again.

rollback: delete the inserted three lines.
decision: accepted by the human on 2026-11-03
