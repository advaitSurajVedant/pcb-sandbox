---
name: plan-prelaunch-check-misses-wall-made-by-fr-end-stretch
description: Pre-route lane check can't see a wall that Freerouting's own end stretches make (E303 srambo /A13); before speccing a pre-route fix, ask where the lane ends vs the walled pad
metadata:
  type: feedback
---
A pre-route check of fixed lanes can only see walls the lanes themselves make. E303: srambo's /A13 (U1-49/P11-3) is walled in the final board, but planned lanes end ~20 mm short of P11 and on the real lane copper 0 pads are walled; the straight-stub stand-in check walled 7 pads and dropped 24 of 63 lanes (stop line 8). The wall is Freerouting's end stretch from the lane end to the pins.

**Why:** I planned E303 from E301's "lanes RD4 and A14 within 1.2 mm" without asking whether that copper was lane copper or FR copper; one builder step was spent to learn it.

**How to apply:** when an open is "walled by bus wires", first ask the builder (or rg the stage snapshots) whether the blocking copper is fixed lane copper or FR's own end stretch. Lane-to-pad legs are not the answer either: stub/leg planning failed 3x (E247, E248, E250). Next try was E304 (sandwiched non-lane pins join the ribbon). Related: [[plan-copy-wires-between-runs-collide-fix-plan]].
