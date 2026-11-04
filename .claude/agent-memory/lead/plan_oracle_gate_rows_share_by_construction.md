---
name: plan-oracle-gate-rows-share-by-construction
description: E353 gate had "OR via rows share +.15" but both arms change layer as a group, so rows share is high by construction; also how to run a directive's oracle on a lay still broken by mechanics
metadata:
  type: feedback
---
An oracle gate clause that both arms meet by construction decides nothing (E353: R_D designer rows vs R_P plain rule, both lay a whole bundle's layer change as one via row, so "rows share +.15" was free). Gate on the outcome the choice moves (kept side-by-side coverage) only.

**Why:** found at PLAN 11-04 11:50 before the step ran; would have passed on the clause alone.

**How to apply:** for each OR clause of an oracle gate, ask "does the plain arm get this too, by its mechanics?" If yes, drop it. When a directive's first step must run on a lay still broken by mechanics (E352 offsets 20%), scope the oracle to the items the mechanic actually handles (bundles the ribbon lays) and state a minimum set size (20), instead of deferring the directive. See [[plan-choice-oracles-hidden-by-lay-mechanics]], [[plan-oracle-gate-twice-final-bar]].
