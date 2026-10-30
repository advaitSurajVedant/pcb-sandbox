---
name: plan-partial-oracles-fail-test-full-path-ceiling
description: After two partial designer oracles fail in the bundle plan (layer E215, via-row spots E219), test the full designer path as the ceiling before any model (E220)
metadata:
  type: feedback
---
When one-decision oracles from designers' boards fail in the 8.5 bundle plan (E215 majority layer per bundle; E219 via-row
spots + layers: karabas 58 vs R 60 vs random 59.5, earlier-trunk blockers 13->9 but pads 0->10), the next learn exp gives the
whole designer corridor per bundle (cost bias, x0.3) vs R and a wrong-place control (E220), same +6 bar.

**Why:** each partial oracle just moved the blocker from one cause to another; only the full-path ceiling says whether ANY
learnable corridor lets bundles pass each other. If it fails too, the plan's laying step (not a decision) is what fails, and
no model can help there; D006's learn bet must then move to another cause (via 136 / wires 69 in WHERE IT FAILS).

**How to apply:** at E220's verdict: GO -> train a corridor model (held-out by board); NO-GO -> don't open another bundle-plan
oracle; pick a learn target from the full route (E216 read) or the autopsy's via cause. See [[plan-learn-stop-next-cause-layer-not-order]].
