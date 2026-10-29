---
name: plan-learn-test-use-with-oracle-labels-first
description: Learn bet failed 34x on ranking checks with an untested use; before the next model, a diagnose runs the use with perfect (oracle) labels (E194 stop → E199)
metadata:
  type: feedback
---
Before training a model for a use (e.g. vias up front in the via-free plan), run the use with perfect labels and no model as a 1-2 step diagnose; train only if the oracle arm beats control and a random same-size set.

**Why:** E194 (3-run averaged labels, 40 boards, 279 positives) ranked worse than the one-run E167 model (AUC .71 vs .80) and both lost to a plain crossing count on Aleste (.44/.32 vs .80). Averaging labels did not fix it, and no learn experiment had ever tested whether its use helps the router at all. 2026-10-29 E199 opened for this.

Repeated 10-29 when skipped: E212 bundle-keep model beat rules held-out (AUC .84) but in the core laid 54/87 vs 60 with no calls; the core's bottleneck was trunk fit, not keep calls. E215 now runs oracle trunk layers first (GO = +5 laid).

**How to apply:** for any new learn experiment, the check's first step is the oracle use test (oracle vs control vs random arms, pre-ruled GO); if E199 says no, move the learning bet to another failure (free/wires) rather than another via-need model. Related: [[plan-per-board-run-label-noise-measure-first]].
