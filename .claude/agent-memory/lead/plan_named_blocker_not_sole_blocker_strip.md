---
name: plan-named-blocker-not-sole-blocker-strip
description: Autopsy blocker lists overcount pre-laid copper's blame (E253 named 11/20, strip frees only 6/20); use a strip test before a stop rule on "X in the way"
metadata:
  type: feedback
---
A net named in an open's blocker list is not the sole blocker. E253 H (26 legal bus wires fixed, P8000): a grafted net was
named in 11 of 20 wire-blocked opens, but removing all 339 grafted segments freed only 6 (1 free, 5 via); 14 stayed blocked
by Freerouting's own copper. Fixed copper hurts mostly by displacing FR's other routes, not by direct blocking.
**Why:** my stop rule "most wire-blocked opens have a laid bus wire in the way" read true by names, false by strip.
**How to apply:** write blame-based stop rules as strip counts (remove copper X, re-autopsy, count opens freed), and spec
the strip in the same step as the arm's row. Related: [[plan-prelaid-lost-fifth-time-bundle-after-route]].
