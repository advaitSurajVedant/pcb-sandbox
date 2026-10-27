---
name: plan-check-similar-before-why-new-data-scale-claim
description: Lead PLAN wrote a why-new claiming "10x data" for a learn exp without exp similar; E145 had already trained on 710 boards, so E162 was a repeat and was stopped unrun
metadata:
  type: feedback
---

Before `lab.py exp new` with a --why-new that claims what past exps lacked (data size, features, use), run
`lab.py exp similar` on the idea AND read the top hits' lessons (`exp show E<n> | rg '"lesson"'`). Don't go by memory
of one past exp's data.

**Why:** 10-27 PLAN: I wrote E162 ("200+ designer boards, 10x E149/E153's ~18") from memory; exp new then listed E145
(designer one-layer model from 710 boards, 0.821 balanced accuracy on 126 held-out boards). E162 repeated E145 + E153,
so I stopped it unrun and opened E163, which checks the LABEL (designer call vs our planner's legal outcome from
E158's stored runs) instead. Cost: 2 extra tool calls and a stopped record.

**How to apply:** for learn exps, the known state is: designer-label model works (E145), every use of it lost (E145
hard hold, E149 threshold, E153 ranking), plan order has no spread on PSLab/karabas (E158). A new learn idea must
change the label or the use, not the data size. See [[plan-designer-model-fails-our-use-self-generated-labels]].
