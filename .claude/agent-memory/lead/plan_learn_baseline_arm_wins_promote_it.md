---
name: plan-learn-baseline-arm-wins-promote-it
description: E251 s1 the learn exp's plain baseline (own A* finisher, 27/100 kept, 0 DRC) beat the model (21); chain test A+M vs A+A decides the model, the baseline becomes its own finisher exp
metadata:
  type: project
---
When a learn experiment's plain baseline arm is the real gain (E251 s1 Aleste: own two-layer A* kept 27 of 100 via opens, model spots 21, random 11, Freerouting 0 in E249), don't call it a model GO or stop the exp early. Last step = chain test (baseline then model on the leftovers vs baseline twice) + held-out boards + why the baseline missed the rest (alone vs blocked), and a model card.
**Why:** the model lost head-to-head, but it may still add on what the baseline leaves; and the baseline is a finisher worth scoring on all unclean boards.
**How to apply:** at the verdict, if baseline+model <= baseline+baseline, stop with the numbers and open a finisher experiment for the baseline on every unclean board as soon as a slot frees (3-cap; a scoring exp holds a slot). Related: [[plan-whole-board-gate-kept-zero-per-net-accept]], [[plan-fr-one-pass-fails-big-board-use-own-search]].
