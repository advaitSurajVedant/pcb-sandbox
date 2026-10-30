---
name: plan-diagnose-no-rule-learn-spec-torch-only
description: Diagnose found no plain rule (E221 crossings 61%<90%) → same PLAN opens learn exp (E224) with whole-net labels; pyproject has torch only (no sklearn), so spec torch logistic+MLP
metadata:
  type: project
---
E221 (10-29) counted 21684 places where wires cross bundles on 713 designer boards; best rule (pin on other layer) 25% all / 61% decided, under the 90% bar. Same PLAN opened E224 (learn, D006, budget 3): label = which side runs off its own net's main layer at the crossing (no 3 mm window), features our own boards have, split by board, GO >= rule+10 (71% decided), stop < 66%; step 2 = use inside E223's re-lay pass.

**Why:** a diagnose that fails its rule bar hands labels to a learn exp; E212's lesson (model good, calls failed in use) means the use test must be step 2, not later.

**How to apply:** pyproject.toml lists torch but no scikit-learn/lightgbm — spec "torch only: logistic + small MLP" in learn beads, or a new package needs an RFC. Keep feature code under router/ so the later use step can import it. Ordered after the promised side exp (E222) and after the main bet's next step: 7tbk -> 19ec -> E223 s2 -> 7ntm. Related: [[plan-learn-test-use-with-oracle-labels-first]], [[plan-three-oracles-fail-diagnose-crossings]].
