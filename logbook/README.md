# logbook: what happened, step by step (written by the driver and pcb; agents can't edit it)

| File | What it holds | Written by |
|---|---|---|
| RUN_HISTORY.md | every cycle: each step's result, turns, tokens, files, incidents and commit hash; plus setup, upgrade, start, stop and pause events | tools/runlog.py, after every cycle and every pcb action |
| FAILURES.md | every failure and how it was handled: failed or capped steps, usage limits, incidents, supervisor verdicts, driver errors, set-aside changes | tools/runlog.py |
| README.md | this page | the kit |

Raw data behind these pages (machine-readable):
- registry/tokens.jsonl: one record per step (tokens, turns, cost estimate, files, incidents, summary)
- registry/incidents.jsonl: every change a role made outside its area, and what the driver did about it
- ~/.local/state/pcb/events.jsonl: setup, upgrade, start, stop, pause, set-aside and supervisor events
  (outside the repo, so no agent can rewrite it)
- runs/state/health-<cycle>.json: what the driver checked after a cycle with problems
- comms/ops/: the supervisor's reports and its last verdict
- comms/handoffs/<role>/: what each step did, in the role's own words

## How a cycle runs and gets committed
1. tools/cycle.py runs the plan: lead PLAN → builder → referee → lead REVIEW. Each step is one fresh
   `claude -p --agent <role>` session with a turn cap and a budget cap.
2. After each step the driver undoes commits the agent made (keeping the changes, and the commits under
   refs/pcb/agent-commits/: `git log refs/pcb/agent-commits/<cycle>-<role>`), restores ignore rules,
   reverts anything outside the role's area (logged to registry/incidents.jsonl), and commits the step as
   `[<cycle>][<step>] <summary>` (tagged [error] or [limited] when that happened).
3. After the plan it checks health: failed steps (a step stopped by its turn cap counts), 3+ incidents,
   `tools/selftest.py`, progress. If anything is wrong, the supervisor step runs (`[<cycle>][supervisor] ...`),
   writes comms/ops/, and decides: continue, retry one step, or pause. Two mostly-failed cycles in a row pause
   the run regardless.
4. Last, the driver regenerates this logbook and commits it as `[<cycle>][logbook] ...`.

Commits made by you or by pcb on your behalf start with `human:` (setup, upgrades, approved requests,
program.md values, set-aside changes). `git log --oneline` reads as the full story; `pcb report` summarizes it.
