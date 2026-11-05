---
name: plan-lay-arm-chain-inherits-designer-read
description: E369/E365 lay arm RESF inherited E340_ARM=S (designer layers/via spots) through the arm chain; gate passed on a non-scoreable lay (11-05)
metadata:
  type: feedback
---
A lay arm built by chaining dict(ARMS[...]) can inherit a designer-reading switch (E340_ARM=S, E337_DES, E337_ORACLE, E338_REPLAY). E369's 34-board gate passed (+.031) on such an arm and only the builder's route-wiring step caught it; v61's data/trunks were safe (made 02:36 11-04 by the plain e332 lay, before E337 existed).

**Why:** a router may not read the designer's board; a version built on it can't be scored and the steps spent measuring it are wasted.

**How to apply:** before speccing a launch whose arm comes from an older experiment's ARMS chain, rg the arm's env for E340_ARM/E337_/E338_ and require a guard that raises if any is set in the route path. Designer-informed numbers are headroom only; say so in results.
