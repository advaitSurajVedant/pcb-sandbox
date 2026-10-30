---
name: plan-keepouts-worse-plan-not-legal
description: Reserving unlaid buses' planned lanes at laying lost connections (E244 DE seq 15->11) because the plan itself had lane conflicts between buses (7 pairs, 173 segs); fix the plan's legality before reserving
metadata:
  type: feedback
---
When keep-outs of not-yet-laid buses make sequence laying WORSE, the plan is not legal as a whole: lanes of two
buses overlap, so reserving one takes room the other needs (E244 s2: DE 15->11, S 11->7; part A found 7/2 tight
bus pairs). Room-map cell charging ≠ pairwise lane clearance; given designer legs were never checked against other
buses' spines.
**Why:** E244 stopped 2/3; the builder thought the cause was laying (WANDER), but the tight-pair count says plan.
**How to apply:** next core step = plan-level legality (legs first, pairwise lane check, negotiated re-plan, E246);
count conflicts per round; split conflicts leg-leg/leg-spine/spine-spine before blaming laying. See
[[plan-six-part-blame-chain-measure-alone-first]].
