---
name: plan-directive-subexp-p1-passed-over-dep-order
description: A directive's side experiments left at p1 get passed over by each new p0 (D014 E210/E211 0 steps over 3 builder steps) → raise to p0 and add a dep on the main-bet task to fix the order
metadata:
  type: feedback
---
D014 came with three experiments: E209 (main bet, p0) and E210/E211 (p1). Over 3 builder steps every new task
(E209 steps, E207's launch) was p0, so the p1 parts of the owner's directive ran 0 steps: that is queuing a directive.

**Why:** bd ready picks by priority; p1 tasks never run while the lead keeps adding p0 work. Raising them to p0 alone
can let them jump ahead of the main bet (older task first), breaking "main bet every other step".

**How to apply:** at PLAN, if a directive's experiment has 0 steps after 2 builder steps, set its task p0 and
`bd dep add <its task> <the main-bet task>` so it runs right after; pair any launch-only step with a light part of
the other (here: E210's profile from traces on disk). Related: [[plan-launch-step-pair-with-light-task]].
