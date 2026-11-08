---
name: plan-idle-cycles-chain-referee-queue
description: Driver job wait never engages when referee beads queue behind its running job; chain them with bd deps so bd ready is empty
metadata:
  type: feedback
---
tools/cycle.py nothing_ready() counts any ready builder/referee bead (lead beads don't count). Queued referee
score beads behind a running scoring job made 15 idle cycles in 70 min ($0.33 each) on 11-08.
**Why:** the referee scores one at a time, so the queue never moves until the running bead closes anyway.
**How to apply:** when queueing >1 score bead, `bd dep add <next> --blocked-by <running>` in queue order; verify
`bd ready -l role:referee --json` = []. After a verdict, check the next one became ready.
