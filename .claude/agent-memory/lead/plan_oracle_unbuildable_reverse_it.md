---
name: plan-oracle-unbuildable-reverse-it
description: When a "copy the designer's X onto our Y" oracle is unbuildable because the two differ in Y too (E502 s1 paths 7-8% overlap), reverse it: designer's Y with our X, plus a no-job COUPLED branch
metadata:
  type: feedback
---
An oracle that transplants one property (layers) from the designer's copper onto ours fails to build when the two also differ in the other property (path): E502 s1, our KK bus and the designer's shared only 7-8% of length within 8 mm. The builder dismissed the reverse oracle ("P already survives"), which is exactly the useful test.

**Why:** the question (which property saves the designer's copper) is still answerable from the designer's side: remove its layer changes, keep its path.
**How to apply:** respec the next step as the reverse oracle (designer path flattened to each single layer), run the same checker; pre-register a no-job branch (all flattened variants clash = COUPLED, stop) and a job branch with 20% bands; add piece count/mean length as a column. Write in the bead why the reverse test answers the question so a fresh builder doesn't skip it. lab.py exp step is builder-only: put lead pre-registrations in the bead spec and STATUS.
