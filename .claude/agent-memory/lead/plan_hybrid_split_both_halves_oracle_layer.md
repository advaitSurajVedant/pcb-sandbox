---
name: plan-hybrid-split-both-halves-oracle-layer
description: E474 s1 hybrids showed both halves fail separately (lanes 52, fans 40); s2 restated gate per half + oracle row before a layer rule; per-wire not per-bundle layers
metadata:
  type: project
---
When a half-swap shows both halves fail independently (E474 s1: designer fans + our lanes 108 clashes, our fans + designer lanes 54), the record's "clash 0" GO is unreachable by building one half: restate the step gate per half (lane-lane 0, fan-lane <= hybrid level) and say so openly.
**Why:** "sbs follows lanes" is a correlation from one hybrid; layer vs path not yet split. Also the designer splits ONE ribbon per wire across F/B (U1 F3/B4), so a per-bundle layer rule can't copy it.
**How to apply:** next step carries ORACLE (our search + designer per-net layer) / OWN rule / baseline rows with a stop rule on ORACLE; check the search can even express the designer's shape (sub-ribbons) before specing a rule. Plan the launcher+read steps into the budget at once. See [[plan-oracle-pass-own-fail-check-construction]].
