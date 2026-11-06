---
name: plan-critic-from-own-copper-underfits
description: E386 window critic from our copper (+.06/+.12 vs hand rule, train rho = held-out .50/.48) failed; learn bet moved to predicting designer window contents from pads+ratsnest on 211 manifest boards (E388)
metadata:
  type: project
---
E386 (11-05): ridge/MLP on our-copper window features vs hand rule, 56 dev boards, 5 board folds: s_vias .48 vs .43, s_sbs .29 vs .18, whole score hand .647 beat models. Train rho ~ held-out rho, so inputs lack signal (not overfit).

**Why:** designer-relative labels can't be read from our copper alone; the hand rule already ranks windows well enough.

**How to apply:** for a designer-free reference, learn the designer's window contents from pads/ratsnest on the 211 boards of data/manifest.jsonl (no split field; exclude dev-v2 ids) — E388. If train rho ≈ held-out rho in a model card, say "inputs too weak", don't add model capacity. See [[plan-learn-bet-to-window-critic]].
