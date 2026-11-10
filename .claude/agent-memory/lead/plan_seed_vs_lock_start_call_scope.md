---
name: plan-seed-vs-lock-start-call-scope
description: E491 P (designer bus seeded unlocked) 30 ≈ C2 held 29 vs plain 45/45 → START means "lock not needed", NOT "any seed works"; own-plan seed is the next test; 3rd launcher scoring crash
metadata:
  type: feedback
---
A diagnose arm that seeds the DESIGNER's copper as movable wires and matches the held arm only shows the lock is
unnecessary; it does not show that an arbitrary or our own planned seed gives the gain.

**Why:** E491 (11-10) P 30 opens, C2 29, plain (E487, other job) 45/45; fr_unrouted 72/71 vs plain 89, so the gain lands
in the Freerouting stage from seeded copper. Cross-job baseline is only licensed because C2 repeated C (29 v 31).
Launcher scoring crashed a 3rd time (E485, E488, E491: json.loads on 2-object autopsy stdout); dry-runs skip scoring.

**How to apply:** write START calls and lessons as "seeded designer bus, unlocked, gives the gain; own seed untested";
next test = our own planned bus seeded movable vs plain in the same job. Poll a deferred job at PLAN; read arm
autopsy.json directly (raw_decode) instead of adding a rescore step. Launch beads: dry-run scoring on a routed board.
Related: [[plan-launcher-scoring-crash-rescore-offline]], [[plan-confound-runpath-control-arms]].
