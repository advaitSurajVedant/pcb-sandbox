---
name: plan-bundle-measure-plain-input
description: Bundle score run with an arm's own input (grafted copper already in it) as the "unrouted" board undercounts badly (E253 H 297 mm vs 2016 mm on the plain input) → always spec the plain unrouted board as input
metadata:
  type: project
---
E253 (2026-10-30): arm H's bundle total read 296.8 mm against V 1894 mm, and I planned around "the plan loses bundle length". The builder found it used H's input (graft copper present) as `autopsy.py bundles <input>`, so only 7 bundles of 24 wires were found. On the plain input H kept 2016 mm (> V); graft alone 1765 mm.

**Why:** bundles are found from pins on the unrouted board; pre-laid copper hides them.
**How to apply:** any bead that scores bundles for an arm with pre-laid/grafted copper names the plain unrouted board as `input` and the arm's out as `--routed`. A big bundle drop on such an arm → suspect the input first. Related: [[plan-prelaid-lost-fifth-time-bundle-after-route]].
