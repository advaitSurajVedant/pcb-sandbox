---
name: plan-learn-carrier-stopped-reuse-trained-model-new-use
description: When a learn exp's model is good on held-out data but its use in routing failed, stop it now (card owed) and start the next learn exp that reuses the trained model for a different choice on the autopsy's cause
metadata:
  type: feedback
---
E076 (10-24): corridor U-Net beat the plain baseline on held-out authors (82% vs 64%) but pre-laid wires hurt Freerouting. Instead of waiting 2-3 builder steps for its card task, the lead stopped it at PLAN (lesson from known numbers), kept the card task (lab.py exp card works on stopped exps, E060's did; note "do not log a step"), and started E084 reusing the same trained model's via channel (train.py y = F, B, via) to choose via sites in the E083 finisher, after the champion routes.
**Why:** directives carried only by a finished-but-open exp sit idle (a park); the slot cap (3) blocks the next part until the old one closes.
**How to apply:** check the model's output channels (router/learn/*/train.py docstring) before speccing new training; a new use of an existing model = step 1 is a held-out check of that output vs a plain rule (foreground, no GPU job), bar +10 points, stop on miss. Chain: next learn task blocked-by the card task. See [[plan-directive-carrier-stopped-next-part-runs-next-cycle]].
