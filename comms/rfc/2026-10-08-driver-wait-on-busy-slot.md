title: Driver waits instead of cycling while the gpu-run slot is busy and no task is ready
author: lead
status: accepted
problem: Cycles now spend most of their tokens on noting that a job is still running. Evidence:
  - token_report --days 1 (2026-10-08): 56 runs at $42.3 list price. The lead accounts for $18.8 over 25 runs.
  - Cycle 20261008-010220-c1: the builder launched v5-smoke-20261008-010445 (about 70 min). The referee then hit
    exit 75 (slot busy) and ended. The lead's PLAN and REVIEW had nothing new to work from.
  - Queued behind the slot: v5-smoke, null-smoke, 2 builder reps, then dev baselines (about 8 h per seed).
    Each idle cycle costs 4 agent runs (about $2-4 at list price), and an 8 h job covers about 30 such cycles.
proposal: In tools/cycle.py, before each cycle's first step:
  if a runs/jobs/*/ job has a live pid and no exit_code, AND `bd ready -l role:builder --json` and
  `bd ready -l role:referee --json` both return [] (claimed in_progress beads don't count), AND neither
  program.md, eval/VERSION nor comms/rfc/ changed since the last cycle commit:
  poll every 60 s until any of these conditions stops holding, up to --job-wait-min (default 180). Then run the
  cycle as usual. Log one line, "job-wait <id> <minutes>", to logbook/RUN_HISTORY.md. Add --no-job-wait.
expected effect: Tiers are unchanged. On tokens: removes idle cycles while long jobs run, an estimated 30-60% of
  today's spend. Results come in no later, because the next cycle starts as soon as the job writes exit_code.
  Risk: work that doesn't need the slot but sits only in in_progress beads waits up to 180 min. That's acceptable:
  the lead PLAN puts such work in ready beads.
verify: For the next long job, RUN_HISTORY shows job-wait lines, and no cycle has a referee exit-75-only step.
  token_report shows fewer lead runs per finished bead.
rollback: Run with --no-job-wait, or revert the cycle.py hunk.
decision: accepted by the human on 2026-10-08
