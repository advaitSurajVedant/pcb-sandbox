---
name: pending-vs-evaluated
description: How to compare registry/pending.txt with scoreboard/evaluated.txt without a false "missing" count (evaluated lines carry a sha)
metadata:
  type: reference
---

scoreboard/evaluated.txt lines read "<id> <sha>" (e.g. "fr-keepout@v23 4e90a05"); registry/pending.txt lines are mostly bare ids.
A plain `comm` of the two files reports every id as missing (15 of 15 on 2026-10-14).
**How to apply:** compare by the first field only: `cut -d' ' -f1 <file> | sort -u` on both files, then `comm -23 pending evaluated`.
