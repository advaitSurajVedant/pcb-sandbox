---
name: plan-router-run-labels-noise-use-plan-alone-reward
description: E331 via-cost pick failed and 120ch same-router repeats were 20 vs 5 open even with the E190 pass on; run-based learning labels are noise, so E335 uses a lay-alone reward (designer side-by-side mm kept)
metadata:
  type: project
---
Run-based labels for learning are noise even with the end-of-run pass on: E331 (11-04) 120-channel default full runs left 20 and 5 open (E324 had said pass-on repeats agree within 1; that held only on other boards). The picked via cost lost (120ch 41,34 vs 20,5; PSLab tie), and the quarter-run ranking held on neither board.

**Why:** a learning bet needs a reward that repeats. The lay's copper now survives Freerouting 94-105% (E333), so the lay alone scored by designer side-by-side mm kept is repeatable and takes minutes.

**How to apply:** before any learning exp that labels from router runs, demand ≥3 repeats per label or use a router-free reward (E335). Gate each learning exp on an oracle/headroom step (best-of-K variants vs default) before training; see [[plan-learn-pick-already-best-oracle-gate]].
