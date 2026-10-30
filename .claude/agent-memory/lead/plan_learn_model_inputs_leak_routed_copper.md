---
name: plan-learn-model-inputs-leak-routed-copper
description: Via-site model (E125/E206) held-out 43.8% but 10% on our boards; its inputs had the routed board's own-net and other-net copper (leak + absent at use) → measure channels zeroed first (E228)
metadata:
  type: project
---
A learned model that scores high on designers' held-out boards but near the rule on ours: check its INPUT channels for copper of the finished board (router/learn/viaspot/data.py: per layer own-net and other-net copper). Own-net copper points at the label; other-net copper is missing on our unrouted input. E206 got 3/30 (10%, rule 6.7%) vs held-out 43.8%/7.6%, with several held-out boards at 1.0.

**Why:** 43 learn tries without a gain; the one oracle that worked (E204 designer via sites: PSLab via opens 14→1, 120ch 16→4) gave a real target, and the model failure had a plain data cause nobody measured.

**How to apply:** before a learn exp reuses an old model, ask "are its inputs available at use time?"; spec a zeroed-channel rescore as step 1 (foreground, no job) and retrain on use-time inputs. Related: [[plan-oracle-sites-go-where-labels-failed]], [[plan-learn-test-use-with-oracle-labels-first]].
