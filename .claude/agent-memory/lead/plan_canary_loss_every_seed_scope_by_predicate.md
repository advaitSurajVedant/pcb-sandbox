---
name: plan-canary-loss-every-seed-scope-by-predicate
description: E508 rules fix gained 19-28 opens every seed but canary 74Logic lost 1 every seed (FR unrouted) → NO-GO, scope by the DSN-check predicate, not widen gate; core moves to rules-in-DSN (E509)
metadata:
  type: feedback
---
When a version's gain holds on every seed but a clean canary loses the same connection on every seed (E508: 74Logic B 1/1/1 v PLAIN 0, fr1_unrouted=1, FR wall 830-880 s v 540-610 s), it is a real loss, not noise: take the pre-registered NO-GO branch.
**Why:** widening the gate after the fact repeats old mistakes ([[plan-canary-zero-gate-vs-noise-band]]); the loss came from Freerouting under the extra rules.
**How to apply:** next step asks whether the fix's own trigger (DSN check) fires on the canary; if not, register the version scoped to boards where it fires. Also: after 23 seeded/held-copper core misses, the core lever moved to rules handed to Freerouting in the DSN (E509 diagnose, per-bundle class arms).
