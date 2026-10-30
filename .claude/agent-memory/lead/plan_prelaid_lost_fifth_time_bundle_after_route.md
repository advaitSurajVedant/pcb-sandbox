---
name: plan-prelaid-lost-fifth-time-bundle-after-route
description: Fixed bundle copper before routing lost a 5th time (E216 karabas 122-127 vs 22); hard layer holds failed (E142/E145) → main bet moved to bundles re-laid after v40's route, accept-or-restore (E223)
metadata:
  type: project
---
E216 (core, D014) laid the plan's bundles first: karabas 122-127 opens vs v40 22, P8000 32-34 vs 18; every wire-blocked open had a bundle net in the way (104/104); TRUNK-only no better. Builder's read offered (a) plan as Freerouting per-net layer hints or (b) bundle after route. `exp similar` showed (a) ≈ E142/E145 (hard layer hold failed) → picked (b) as new exp E223 (not E216 step 3: different idea), budget 4.

**Why:** pre-laid copper lost on E197/E200/E202/E216; accept-or-restore after a full route cannot end worse than v40, and the bundle score measures the win.
**How to apply:** E223 step 1 builds under router/ (launch refused for scripts/ and same-step code, see [[plan-launch-spec-gpurun-scripts-dir-refused]]); step 2 launches. If E223 lays few ribbons in routed copper, the next idea must come from E221's crossing counts, not another pre-laid variant. Related: [[plan-prelaid-copper-shifts-cause-to-via]].
