---
name: plan-dryfit-nogo-split-variants-and-pad-model
description: E472 s1 dry-fit NO-GO with builder proposing two fixes at once + pad hits despite clean-mask search → spec per-variant rows and check mask vs gate pad model first
metadata:
  type: feedback
---
When a dry fit fails on clashes/pad hits although the search ran on a "clean" mask (E472 s1: 5/6 ribbons, clashes 218, pad-hit 85.5 vs 55.7), the next bead (a) first asks whether the hits sit inside the mask's obstacles or outside (mask true shapes vs gate box test = mismatch, no search can pass), and (b) splits the builder's combined fix into rows (flip only / turn-aware only / both) so the lesson can name what worked. Also check the open-net list before a new exp for a side bundle (J6-U2 not among karabas opens → reported column, not exp).
**Why:** combined fixes hid which part worked in E453/E465 chains; pad-model mismatch already bit E343/E451.
**How to apply:** any dry-fit NO-GO whose builder suggests 2+ changes; give a stop rule for the last dry-fit step.
