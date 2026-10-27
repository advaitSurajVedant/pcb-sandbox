---
name: plan-preset-unit-holds-side-finding-names-next-label
description: Label-check gate passes by one unit (nets) and fails by the pre-set one (connections) → hold the pre-set unit, stop; the step's side numbers name the next learn label
metadata:
  type: feedback
---
E163 (2026-10-27): designer one-layer call vs our plan's outcome. Pre-set rule by connections: 1 of 3 boards ≥25% → STOP;
by net count it would be GO (builder flagged both and left the call to the lead). Held the pre-set unit and stopped.
The step's side numbers (plan nets blamed for 9 of 13 wire opens on PSLab) named the next label: harm to others (E164).

**Why:** switching the unit after seeing numbers is fitting the gate; the one-sided disagreement (plan lays only bundles)
showed the extra net-count disagreement was plan scope, not label error.
**How to apply:** when a builder reports a gate both ways, rule by the unit written in the check; look in the same step's
extra measures for the next experiment's label/target before opening a new learn exp; run exp similar first (E141 was the
close past: 18 boards, lost to crossing count) and gate the new one on baseline headroom before training. A foreground
pilot beside a timed job: cap side-by-side runs so the job's wall clock is not contaminated ([[plan-serial-runs-too-slow-run-side-by-side]]).
