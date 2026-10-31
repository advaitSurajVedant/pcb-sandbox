---
name: plan-proxy-moved-target-did-not
description: E284 lanes cut the weave proxy (karabas 45->0 mm) while the target kept-mm fell 1157->805 on the full board; split the target per bundle + run noise before the next core idea, don't run a finisher re-read
metadata:
  type: project
---
A proxy can move the right way while the target moves the wrong way. E284 (full boards, Router v40, one seed): gated lanes cut karabas-nano span weave 45->0 and leg weave 246->98, yet kept side-by-side mm fell 1157->805 (-30%) and unconnected rose 20->24; srambo kept 867->906. Bundle-only boards had shown kept +9% (866->944), so the bundle-only harness did not predict the full board.

**Why:** weave was chosen as the gate and STOP measure; kept mm is what the bundle score counts. My s7 spec (own-search finisher, then re-judge) could only close opens, never win back 350 mm of kept length, so it was dropped (2026-10-31, c20261031-115832-c1).

**How to apply:** stop lines for core exps on kept mm itself, with a run-to-run range (3 Referee runs or 3 seeds) before reading a single-seed drop; when a GO line fails on a quantity a later stage cannot touch, don't spend the "between" step on that stage — spend it naming the part (per-bundle split, laned vs unlaned). Related: [[plan-split-whole-net-metric-by-bundle-span]], [[plan-fix-helps-only-where-failure-present-gate-it]].
