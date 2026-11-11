---
name: plan-canary-loss-split-rule-parts-scope
description: Before scoping a multi-part fix by a predicate, read the single-part arm rows: which part carries each gain and which part causes the canary loss (E508 11-11)
metadata:
  type: project
---
E508 (spacing rules to Freerouting): B = margin + pad rings. Seed-0 arm A (margin only) carried ExG's gain (9->2) but not P8000's (19->17; B 6), and margin alone lost 74Logic's D7. The ring predicate doesn't flag 74Logic, so scoping B by it removes the loss without dropping the margin where it helps.

**Why:** the builder proposed "scope by predicate" without saying which part the predicate gates; a rings-only scope would have kept the 74Logic risk off but might lose ExG's gain, and a margin-everywhere version keeps the loss.

**How to apply:** when a canary loses under a combined fix, read the per-part arm rows (table.md) before writing the scoped-version bead; put the predicate in router code (no board-name list), unit-test that unflagged canaries get a byte-identical input, and pre-run untested flagged boards (extend budget +1 rather than registering blind). Related: [[plan-canary-loss-every-seed-scope-by-predicate]].
