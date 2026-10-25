---
name: plan-probe-go-with-baseline-shorts-order-by-referee-slot
description: Probe meets its bars but "0 shorts" fails with the same shorts in the baseline run → GO, move the shorts bar to after v40's own stages; order the port behind a waiting directive task when the Referee slot is busy anyway
metadata:
  type: feedback
---
E095 s1 (10-24): Aleste power-first probe met 3 numeric bars (422 vs 660 opens) but had 2 shorts, the same 2 the full v40 run has (Freerouting's). Called GO; step 2's register rule asks 0 shorts AFTER v40's own legalize stages (the probe skipped them).

**Why:** the probe bypasses the stages that remove shorting copper; failing it on baseline shorts would kill the biggest gain on the biggest cause.

**How to apply:** when a probe's legality bar fails, compare with the baseline run on the same board first; if equal, carry the bar into the version's step (after its own stages). For ordering: if the Referee slot is held by another job (gpu-run --status <id>), registering a version one cycle later costs nothing — run the waiting directive carrier's task first (p0), the port next (p1). See [[plan-launch-step-pairs-with-other-experiment]].
