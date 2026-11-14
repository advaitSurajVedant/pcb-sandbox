---
name: plan-exp-new-created-despite-similar-print
description: lab.py exp new printed the similar list (looked like a refusal) but had created the experiment; retry made a duplicate (E540/E541, 11-14)
metadata:
  type: feedback
---
`lab.py exp new` output that ends with the similar list is not necessarily a refusal: on 11-14 the first call created E540,
my retry with --why-new created E541 (duplicate, stopped).
**Why:** tail -3 showed only the similar lines, not the "created"/"refused" line.
**How to apply:** after exp new, run `lab.py exp list | tail -3` before retrying; print the whole output, not tail.
