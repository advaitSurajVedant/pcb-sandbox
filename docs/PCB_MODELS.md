# pcb 8.6: the strategy model (approved 2026-11-09)

## What you asked
Use Fable 5.2 when the work needs it: for the harder decisions, thinking of new strategies and new ideas, as the leader
of the other models.

## What changed
- The builder and the Referee stay on Sonnet 5.5 and the lead on Opus 5.5 for its routine plans.
- When a decision is due, pcb runs the lead's step on Fable 5.2 (claude-fable-5-2, released 2026-11-09). The prompt
  starts with STRATEGY and says why. The lead's brief has a STRATEGY part: read the evidence and the lessons since the
  last strategy step, write comms/plans/strategy-<date>-<hhmm>.md (what the numbers say, three to five options with
  at least one that changes the approach, the pick, what would change it, what to stop), then carry it out with the
  PLAN steps, writing the builder's tasks for a smaller model.
- Due, in this order: your request (pcb think "<why>", or the dashboard's button); a new directive of yours; the
  lead's request (lab.py think "<why>"); an experiment that ended (a diagnosis aside); an experiment that used its
  budget; fewer than 3 experiments open for a day; two days without one. The first cycle after pcb 8.6 starts with a
  strategy review.
- Limits: at most 3 a day, 3 hours apart; your requests aside (PCB_STRATEGY_PER_DAY and PCB_STRATEGY_GAP_H change
  them). A strategy step may spend up to 2.5 times the lead's cap at list price, and counts in the day's budget.
- Fall back: tools/cycle.py runs the step with --fallback-model opus. If Fable 5.2 can't run it (the Fable share of the
  plan's weekly limit is used, a refusal, an error before any work, a Claude Code older than 2.1.321), the step runs
  again at once on Opus with the same STRATEGY prompt, and pcb waits until the limit resets (or 6 hours) before it
  asks for Fable again. The dashboard and pcb think say what happened.

## How to use it
- pcb think: the last strategy steps, which model ran them, and when the next one comes.
- pcb think "<what you want rethought>": the lead's next step runs on Fable 5.2, whatever today's count.
- pcb think off | on.
- The dashboard: the Now tab says when a step runs on Fable 5.2 and why, and has a button to ask for one.

## Why not every step
Fable models draw on the plan's weekly usage faster than other models, and on Max at most half of the weekly limit can
go to them. The decisions are where a stronger model pays off; most steps are bookkeeping and code, where Opus and
Sonnet do well.

## Sources
- Claude Fable 5.2 model page: https://platform.claude.com/docs/en/models/fable-5-2/overview
- Introducing Claude Fable 5.2: https://www.anthropic.com/claude-fable-and-mythos-5-2
- Fable models on your plan: https://support.claude.com/en/articles/15424964-claude-fable-5-promotional-access
