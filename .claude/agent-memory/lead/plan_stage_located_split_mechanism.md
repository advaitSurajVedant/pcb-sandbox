---
name: plan-stage-located-split-mechanism
description: When a diagnose locates the losing stage (E493: inside Freerouting) but not the mechanism, run one no-job mechanism split before any fix; builder's fix idea may already be closed
metadata:
  type: feedback
---
Stage located is not mechanism named (E493 s2: plan in DSN, not in SES; builder proposed fixed/protect, already closed by E458/E312).
**Why:** fixes shaped from a guessed mechanism (E477/E478/E483) wasted steps; same pass-1 violation count in both arms (179) hinted removal before routing.
**How to apply:** stop the stage diag, open a 1-step no-job split (ends on pads, piece gaps, self-clash per E481, FR log counts read v pass 1, toy DSN last) with pre-registered calls; check the builder's fix idea against past lessons before passing it on. See [[plan-fr-rips-plan-check-why-before-fix-type]].
