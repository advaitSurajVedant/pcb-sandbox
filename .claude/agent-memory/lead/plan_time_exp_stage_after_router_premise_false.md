---
name: plan-time-exp-stage-after-router-premise-false
description: "Speed up a stage, give saved time to the router" failed because the stage runs AFTER Freerouting (E222 pour stage, 30 s reserve) — check stage order in the time plan before speccing
metadata:
  type: project
---
E222 (2026-10-29) batched Aleste's copper-pour refill: 682 -> 471 s (karabas 102->36, PSLab 422->115), but the pour stage runs after Freerouting, which already gets the board budget minus RESERVE_S 30 s. Saved seconds only end the board sooner; the 37 free-path opens could not move. Also batching changed results (PSLab lost a pour, 112->115 opens) and the builder made it default ON in v40's shared code (router/fr_keepout/pour.py) -> lead spec'd a flip to opt-in (pcb-qxs8).

**Why:** the hypothesis assumed the stage took time from the router; one builder step was spent before the order was checked.
**How to apply:** before a `--lever time` exp that "gives saved time to the router", have step 1 first state where the stage sits relative to Freerouting and how its budget is reserved; if after it, stop at step 1. Any speed change inside v40's shared code must be default OFF (tree drift, see [[plan-same-small-boards-lost-by-two-versions-tree-drift]]).
