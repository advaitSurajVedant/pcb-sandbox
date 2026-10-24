---
name: plan-exp-similar-query-phrasing-mechanism-words
description: exp similar ranks the true past match low when the query is long prose; exp new's own check surfaced E039 (same part-turning idea) only after creation
metadata:
  type: feedback
---
Before `lab.py exp new`, run `exp similar` with 2 short phrasings built from the mechanism words (e.g. "4 turns cut crossings", "part rotation bus order") and `rg -l -i "<switch word>" router/ lab/experiments/`; write --why-new against the closest hit, not the first list.
**Why:** 10-24 E070 (turn parts so buses run uncrossed): a long query showed E048 at 0.22; exp new then listed E039 (placement-v13 --group-lineup, 4 turns to cut crossings, code in router/place/group_lineup.py, never scored) at 0.33, so the why-new named the wrong past idea. Fixed by the spec's "Already tried" + reuse clause.
**How to apply:** any new exp on an old lever (place, fr-wrapper). Related: [[plan-exp-similar-misses-pre8-work-check-risks]].
