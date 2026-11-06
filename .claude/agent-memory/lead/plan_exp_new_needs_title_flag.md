---
name: plan-exp-new-needs-title-flag
description: lab.py exp new takes the title as --title, not positional; a grep filter hid the refusal (rc=2) on 11-05
metadata:
  type: feedback
---
`lab.py exp new` needs `--title "..."`; a positional title fails with rc=2 "missing: title".
**Why:** 11-05 (E385) a `| grep ^E3` filter hid the refusal and cost two extra calls.
11-06: no --idea flag either (rc 2); the idea goes in --hypothesis. Fields: --title --lever --directive --target --hypothesis --change --check --budget --why-new.
**How to apply:** write output to $TMPDIR file, echo rc, head it; check id on first line. See [[plan-exp-new-output-tail-duplicate]].
