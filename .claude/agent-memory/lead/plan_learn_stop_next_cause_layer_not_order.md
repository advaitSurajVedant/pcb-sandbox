---
name: plan-learn-stop-next-cause-layer-not-order
description: When a learn exp hits its stop rule (E218 pads 7<8), the next learn exp for the directive attacks the leftover cause; for "blocked by earlier bundle" pick where-to-change-layer (oracle first), not order
metadata:
  type: feedback
---
E218 stopped by its own rule (pad-blocked leftovers 7 < 8); the leftover cause was "earlier trunk blocks" (23/32).
Order learning has failed 3x (E064, E157, E158: shortest-first best of 16), so the next learn exp (E219) took the
Direction learn bet's other half: where designers change a bundle's layer (via rows), oracle spots first vs arm R and a
random-spot arm, model only if oracle lays >= 6 more wires.
**Why:** the directive (D006) must keep an experiment; a stopped learn exp leaves it bare unless the same PLAN opens the next.
**How to apply:** in the PLAN that stops a directive's learn exp, read the leftover cause split, run exp similar, open the
next exp with an oracle step + random arm, and re-point the directive's plan (directive read --exp). See [[plan-oracle-sites-go-where-labels-failed]].
