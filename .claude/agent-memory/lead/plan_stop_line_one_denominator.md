---
name: plan-stop-line-one-denominator
description: E261 s1 coverage stop line mixed denominators (lead's 2518 mm = 3+ wire bundles; builder covered 2+ wire bundles, 3880 mm) -> 54% vs 35%; spec numerator and denominator on the same bundle set
metadata:
  type: feedback
---
A coverage stop line must name its bundle set for numerator AND denominator. E261 s1 (10-31): my line was "< 40% of 2518 mm"
(2518 = designer mm from an older count), the builder's search covered 2+ wire bundles (1355 mm of 3880 = 35%) and
reported 1355/2518 = 54%. In mm the line (1007) was met, as a ratio on one set it was not.

**Why:** a stop decision read off mixed sets can go either way; it cost a judgment call instead of a rule.

**How to apply:** write stop lines as "X mm of Y mm, both on <bundle set>", and ask the builder to print the denominator
it used. Related: [[plan-coverage-ceiling-before-bar]].
