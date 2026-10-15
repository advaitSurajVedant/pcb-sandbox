---
name: review-builder-steps-short-one-part-per-step
description: The builder runs on Sonnet and stops after 15-26 turns (1-2 min); a 5-part step spec gets 1 part done, so spec 1-2 parts per step with a stored number each
metadata:
  type: feedback
---
Builder steps are short: registry/tokens.jsonl on 2026-10-14 shows 15, 25, 15, 26, 18 turns (40-125 s), model
claude-sonnet-5-5 (.claude/agents/builder.md `model: sonnet`, human-owned). My "checkpoint ~50, stop ~65 calls"
budget is far above what it uses. pcb-fpxu step 2 (5 parts a-e) came back with only (a), on a different board set
than asked (30 boards, not the same 9), only the last variant's file stored.

**Why:** a multi-step method plan (6 builder steps before the plateau rule) dies of pace, not of ideas, if each
step does a fifth of its spec.
**How to apply:** at REVIEW read the builder's `turns` and model from tokens.jsonl beside its handoff. At PLAN give
1-2 parts per builder step, each with a done-when that names a stored file and a number, and say which variant's
output must be stored when it compares several. Cut a long method to its smallest routable form. See
[[review-turn-cap-from-tokens-and-split-up-front]] (the Referee's opposite problem: overruns).
