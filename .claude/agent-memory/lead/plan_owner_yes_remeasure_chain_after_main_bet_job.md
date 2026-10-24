---
name: plan-owner-yes-remeasure-chain-after-main-bet-job
description: Owner says yes to a re-measure job while the main bet needs the Referee's one job slot soon → record-only part now, job chained blocked-by the main bet's launch task
metadata:
  type: feedback
---
When the owner approves a Referee measuring run (e.g. e12 release + placement re-measure, 10-24 12:01) and the main bet
will need the Referee's single gpu-run slot within ~2 cycles: split it. The no-job part (record the release, tier check)
is ready now; the job task gets `bd dep add <job task> <main-bet launch task>` so the main bet's route job goes first.
Say the order in STATUS Now ("runs after ..., one job slot") so it reads as ordering, not parking.

**Why:** a 1-2 h placement job launched first would have held the slot past the main bet's next launch (~1 h delay).
**How to apply:** check `git log --oneline -6` for "human: request accepted" commits first — the owner's yes may already
be applied (eval/VERSION, hooks), so the [human] lines just come out of Now. Related: [[plan-one-job-slot-tiny-net-foreground]].
