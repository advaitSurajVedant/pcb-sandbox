---
name: plan-substitute-twice-new-exp-forbid-old-input
description: Builder built a substitute twice (E469 s3 connectors, s4 re-laid first pieces, both joined to old lay) → stop, new exp whose bead forbids the old input and gates on a column not true by construction
metadata:
  type: feedback
---
When a builder twice builds a cheaper substitute for the spec'd mechanism (E469 s3/s4: joins to the old E465 lay instead of a ribbon laid from fan ends), stop the exp with a lesson saying the mechanism was never built, and open a fresh exp (E470) whose bead (a) names the existing tool to reuse (scripts/e465_lay.py search with new endpoints), (b) lists FORBIDDEN inputs with a gate column "old-lay segments used = 0", (c) gates on "pins joined = 2 for all nets" before fit, (d) says "report NOT BUILT, do not substitute".
**Why:** s4's "built" column (ribbon start − fan end = 0.0) was true by construction for a 4 mm patch, so it didn't catch the substitute.
**How to apply:** any "build X, not Y" spec: give the builder the tool for X and a gate column that Y fails. Related [[plan-nogo-on-substitute-mechanism]].
