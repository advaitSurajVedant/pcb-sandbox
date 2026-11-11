---
name: plan-canary-zero-gate-vs-noise-band
description: Single-seed gate with canaries "stay at 0 opens" contradicts its own <5 noise band (E506 B 28->8 but 74Logic 0->1); set canary tolerance over seeds up front
metadata:
  type: feedback
---
E506's gate said "differences under 5 are noise" yet required canaries at exactly 0 opens on one seed; B won -20 opens and failed on a 1-open canary miss. Budget was spent (3 extensions), so I stopped E506 and opened E508 (seed repeat + version, --why-new).
**Why:** a strict-zero canary on one seed makes a big real gain undecidable; reopening costs a whole exp.
**How to apply:** when writing a gate, give canaries a seed-summed tolerance (e.g. <= PLAIN + 1 over 3 seeds) and plan the seeds in the first launch. Also note when the gain cannot turn any board clean (B left 2 and 6): the screen shows it in opens only. Related [[plan-version-precheck-referee-tolerance]].
