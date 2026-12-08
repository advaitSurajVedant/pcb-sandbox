---
name: plan-same-sha-with-pinned-variant
description: Layouts matching record sha when the launcher pins the record's variant does not prove the real pipeline's own pick lands there (E599, 12-08)
metadata:
  type: feedback
---
E599 launcher placed with the record's best_variant pinned + repair: 33/35 same sha. I first wrote "21 clean boards cannot be lost" to the owner. Too strong: it only shows the repair is a no-op on that variant.
**Why:** the pipeline's own variant pick may run after the repair and pick differently.
**How to apply:** say "record layouts unchanged, record results stand"; ask the builder before launch whether the pick runs before/after the change; force untested code paths in the dry run before a 6 h job. Related [[plan-launcher-free-not-record-layout]].
