---
name: plan-diagnose-cap-hit-full-success-lift-cap
description: When a stop-early diagnose says a stage "ended on its own rule", compare tries vs added at the cap; a count cap hit with every try working is a cap-lift fix, boards where most tries fail are not time problems
metadata:
  type: feedback
---
E186 (10-28): v40's grid A* fallback stopped at MAX_TRIES=60 on 120ch and PSLab with 64/64 tries added and 329/388 s left; on ExG/karabas it failed 39/34 tries with 759/1520 s left. Fix exp E187 lifts only the cap (stop on 2 no-gain batches or deadline), targets just the 2 boards where the cap bound.

**Why:** "ended on own rule" lumps a count cap with a no-progress stop; only the first is fixed by more time. E099 (time shares for every stage) lost by starving the fallback, so the why-new must keep the time split.
**How to apply:** in a stop-early table read tried/added/fail per stage; target only boards where the cap bound with high success; ask the builder for the list of boards that reach the cap (only those can change) for the Referee's pre-rule. Related: [[plan-runtime-vs-budget-finds-early-stops]].
