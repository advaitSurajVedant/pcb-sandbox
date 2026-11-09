---
name: plan-layout-fails-measure-designer-same-checker
description: After 3 failed plan layouts on one bus (E478, E483 s1, s1b), run the designer's copper through the SAME checker before a 4th shape (E484)
metadata:
  type: feedback
---
E483 stopped: Aleste clock bus at 0.63 mm pitch with 1.0 mm hop vias cannot be laid pad-free by uniform pitch or minimal shift. Corridor search was tempting but E220/E381/E471 already tested corridors, and a wider corridor does not make a 1.0 mm via fit between 0.63 mm neighbours.
**Why:** the failed layouts rest on unmeasured facts (designer via size, stagger, per-net layers; where our 1.0 mm comes from).
**How to apply:** 2-step no-job diagnose: designer copper through the unchanged checker; call DESIGNER-CLEAN (name the fact → next version's shape) or CHECKER-BUG. See [[plan-designer-passes-swap-halves]], [[plan-failure-moves-downstream-measure-existence]].
