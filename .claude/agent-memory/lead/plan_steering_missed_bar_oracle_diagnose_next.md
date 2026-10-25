---
name: plan-steering-missed-bar-oracle-diagnose-next
description: When a learned steering of X misses its own pre-ruled bar and was the directive's only carrier, stop it and open a diagnose that forces the designer's X (oracle) to learn whether X matters at all
metadata:
  type: feedback
---
A learned cost that should make our choice designer-like misses its pre-ruled bar (E098: corridor network moved bus layer match 25.6% -> 35.4%, bar 50%) and it is the only carrier of 2 directives (D002, D003): stop it by the pre-rule the same PLAN, force-close its read task (bd close --force, it was blocked by another exp's task), and open a diagnose (--lever diagnose, budget 2) that forces the designer's choice exactly (oracle arm) before building any better predictor. Relink both directives with `directive read --exp <new>`.

**Why:** if even the oracle choice doesn't make the board finish, any better model of that choice is wasted; the oracle arm separates "the choice matters" from "our model can't learn it". Repeat watch (core 12 without gain) demands a new idea, and the oracle is a measurement no one had run.

**How to apply:** check before the oracle that E066/E067-style past work (exp similar "shift bundle", "shove compact") doesn't already answer it; fold the second directive's measure-only item into s1; Referee's idle slot (owner-blocked scorer release) launches the job, with a launch task blocked-by the builder s1 and the read blocked-by the launch. Related: [[plan-diagnose-reading-new-exp-fold-second-directive-measure]], [[plan-owner-blocked-referee-task-defer-lend-slot]].
