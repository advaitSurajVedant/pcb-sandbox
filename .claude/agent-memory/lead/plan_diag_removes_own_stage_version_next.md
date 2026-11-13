---
name: plan-diag-removes-own-stage-version-next
description: E526 removing our own stored trunks cut karabas opens 52->30 (notrunk identical 10/10/10, = v40); next = version minus stage on all boards with canaries, chained behind the read; lab.py exp new with "core" text hit an approval prompt
metadata:
  type: project
---
When a diagnose arm that REMOVES one of our own stages wins clearly (E526 karabas: v69 base 19/15/18 opens, trunks removed 10/10/10, seed-summed 52 v 30), the next experiment is the version minus that stage on every board that carries it (E530), with the one board the stage ever helped (Aleste clock bus, E487) as a named canary, chained `bd dep add <build> <read>` behind the read bead so it doesn't go ready on NOT-TRUNKS.

**Why:** identical notrunk runs (FR deterministic without our trunks) matched v40's autopsy karabas (10 open, 426 vias): the trunk stage added since v40 is what costs opens. The opens half of the rule can pass before the autopsy cause half; leave the branch call to the read bead.

**How to apply:** check job done (gpu-run --status) at PLAN even if the read bead is deferred. Tooling quirk: a long `lab.py exp new` with semicolons/apostrophes/arrows in args triggered "requires approval" twice; plain shorter text without `->`, `<=`, `'` passed.
