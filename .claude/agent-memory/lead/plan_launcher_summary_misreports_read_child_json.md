---
name: plan-launcher-summary-misreports-read-child-json
description: A gpu-run launcher's own summary line (codes 1, json false, secs 0) can be wrong while its child runs wrote good per-board JSON; and a fix exp whose premise was a stage order that doesn't exist gets stopped by its pre-rule and reopened with the reorder.
metadata:
  type: feedback
---
E127's job e127-s1 ended exit=0 with out.log `{"codes": all 1, "json": all false, "secs": 0}`, yet all six child runs had written runs/builder/e127/<arm>/<board>.json at the end (~40 min, logs end with the JSON line). Read the per-board JSONs and log tails before ruling a job dead.

Same PLAN: E130's hypothesis assumed E121's in-pad vias existed when ribbons are drawn; the builder found they are placed AFTER the ribbons, tested a substitute (beside-pad vias) and missed the bars. I stopped E130 by its pre-rule and opened E131 = the reorder, with --why-new naming the missing order.

**Why:** a summary written by the launcher (not the children) misread return codes; trusting it would have meant a pointless relaunch. A hypothesis built on an unverified stage order wastes a step.
**How to apply:** at a job read, `ls runs/builder/<exp>/*/` and `tail -n 2` the child logs first. When writing a fix exp that relies on an earlier stage's output (vias, reservations), put "check that stage runs before this one" into step 1's spec. Bash approval refuses for-loops and brace expansion: use head/tail with globs.
