---
name: plan-cause-gate-misses-other-class-rise
description: A gate counting only the targeted cause (wires+free) missed a rise in via-class opens (E428 120-ch 7->14, PSLab 1->9); always add total opens per board to the gate read
metadata:
  type: feedback
---
Gate on the targeted cause AND on total autopsy opens per board.
**Why:** E428 block-first cut in-block wires+free by ~3 but via-class opens doubled on 120-channel and PSLab; the cause-only gate would have passed a regression in the goal metric. Stage 1 also routed only 7/73 in-block nets on 120-ch, so the idea was barely exercised.
**How to apply:** in every read/full-read spec, ask for total opens and each cause class vs the base, plus how much of the new stage actually ran (nets routed per stage), before calling the gate.
