---
name: review-staged-files-frozen-repoint-builder-spec
description: REVIEW when the Referee freezes files a builder spec reads from its staging dir: repoint the bead to the frozen copy and the scorer's own rule function
metadata:
  type: feedback
---
When a Referee step freezes into eval/ the files a builder spec points at in runs/referee/... (staged copies),
append a lead note to the builder's bead at the same REVIEW: read the frozen copy (read-only) and call the scorer's
own function for the rule (e.g. eval.metrics.split_errors) instead of re-coding the rule from my spec's words.

**Why:** at REVIEW c20261014-204009 the e9 freeze (522cb67) also made the "designer's own error" rule stricter
(every owning footprint at the designer's position), so the builder's fast loop, coded from my PLAN note
(type + items only), would have counted differently from the Referee.

**How to apply:** at every REVIEW of a Referee step that adds eval/ files, `rg` the open builder beads' notes for
the staging path; one `bd update <id> --append-notes` each. Related: [[review-nothing-scored]] playbook bullet 15
(the two pin guards of a step that adds eval/ files).
