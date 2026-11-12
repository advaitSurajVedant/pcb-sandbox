---
name: plan-go-per-seed-mechanism-check
description: A pre-registered GO on opens can rest on seeds where the intervention was lost or matched plain (E511 S0 bus lost, S2 = plain) — attribute per seed before the confirm run
metadata:
  type: feedback
---
Before a confirm run of a GO, read the per-seed table: did the intervention survive on the seeds that carry the gain?
E511 (11-12): GO 41 v 51 opens, but S0 (gain 12) lost its staged bus, S2 (gain 14) held the same bus as plain A2,
only S1 changed the bus and gained 5. Also A0==A1 and P0==P1 to 0.1 mm -> "seeds" may not reach Freerouting.
**Why:** the planned confirm launched S0, the seed whose intervention vanished; it would have tested nothing about the bus.
**How to apply:** confirm the seed where the intervention survived; add a mechanism gate (bus mm in FINAL) to the
version branch beside the opens gate; check identical rows across seeds (seed not applied) and two-stage arms getting
extra time outside the budget; hold any "make it a rule" step until the gate passes. See [[plan-only-win-test-seed-source-before-direction-rfc]].
