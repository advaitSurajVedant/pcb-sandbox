---
name: plan-strategy-option-repeat-check-mechanism-words
description: Strategy option scored "similar max 0.27" but was a repeat by mechanism (DSN use_layer E142/E145, via cost E143/E331); run exp similar with mechanism words and read top lessons before opening
metadata:
  type: feedback
---
Strategy 11-10 picked "per-net layer rule + via cost in the DSN" as untried (similar 0.27). It was E142/E145
(router/fr_keepout/e142_layers.py, use_layer: walls others in), E143 (via cost up: worse), E331 (via cost 12 on
120-ch: 41/34 v 20/5). Then I opened E500 (lower via cost) on a false why-new and had to stop it unrun.
**Why:** similarity scores track wording; the lab has 500 experiments and almost every DSN setting has a lesson.
**How to apply:** before Pick or exp new, run exp similar 2-3 times with mechanism words (the setting/file name,
"use_layer", "via_costs", "mask floor", "window re-lay") and read the top 3 lessons in full; the "related (not
refused)" list printed by exp new is a last warning: read it before moving on. See [[plan-strategy-options-run-similar-first]].
