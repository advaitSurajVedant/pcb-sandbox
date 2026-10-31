---
name: plan-prelaid-lost-fifth-time-bundle-after-route
description: Fixed bundle copper before routing lost a 5th time (E216 karabas 122-127 vs 22); hard layer holds failed (E142/E145) → main bet moved to bundles re-laid after v40's route, accept-or-restore (E223)
metadata:
  type: project
---
E216 (core, D014) laid the plan's bundles first: karabas 122-127 opens vs v40 22, P8000 32-34 vs 18; every wire-blocked open had a bundle net in the way (104/104); TRUNK-only no better. Builder's read offered (a) plan as Freerouting per-net layer hints or (b) bundle after route. `exp similar` showed (a) ≈ E142/E145 (hard layer hold failed) → picked (b) as new exp E223 (not E216 step 3: different idea), budget 4.

**Why:** pre-laid copper lost on E197/E200/E202/E216; accept-or-restore after a full route cannot end worse than v40, and the bundle score measures the win.
**How to apply:** E223 step 1 builds under router/ (launch refused for scripts/ and same-step code, see [[plan-launch-spec-gpurun-scripts-dir-refused]]); step 2 launches. If E223 lays few ribbons in routed copper, the next idea must come from E221's crossing counts, not another pre-laid variant. Related: [[plan-prelaid-copper-shifts-cause-to-via]].

6th loss 2026-10-30 (E253 H): even LEGAL region wires (E250, 26 laid, 0 new DRC, FR pass-1 0 violations) held fixed gave P8000 24 opens vs v40 18; 11/20 wire opens list a grafted net (PA0/PA1) as blocker; bundle mm fell 1893 → 297. Legality was not the problem. E253 stop rule points to "plan inside Freerouting cost": that is close to E142/E145 (hard layer holds failed) → run `exp similar` and make the new exp a SOFT cost (via cost / preferred direction per bus, 8.4), say so in --why-new.

7th loss 2026-10-31 (E261 s2): wide stand-ins (soft, FR routes them) for 36 bundles before the route still crowded others: 5 small boards 1441 → 1012 mm, srambo 42 opens (mostly non-stand-in nets), only 4/36 split; pruned to 7 → +43 mm, +286 DRC. Even FR-routed (not fixed) bus copper placed before the rest loses. → E264: post-route, ONE bus at a time, FR routes the stand-in + corridor nets ripped (≤15), per-bus rollback; on small boards with room (E223 failed only on dense boards, own ribbons, no rollback). If E264 also accepts ~0, the bus win needs room the finished board does not have: stop bus-copper variants and spend on the finisher (E252 line).
