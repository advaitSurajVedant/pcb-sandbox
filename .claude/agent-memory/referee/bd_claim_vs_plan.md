---
name: bd-claim-vs-plan
description: bd ready --claim can grab a lower-priority bead than the lead plan says; check STATUS Next and switch claims
metadata:
  type: feedback
---
`bd ready -l role:referee --claim` claimed P2 pcb-7cf while P1 pcb-lp6 was also ready (its blocker had just
closed). The lead plan said lp6 comes first.

**Why:** the claim order is not the plan order. Running the wrong bead wastes the turn budget and leaves the P1 open.

**How to apply:** after claiming, check STATUS.md "Next" against the claimed id. If the plan names another bead,
release the claim (`bd update <id> --status open --assignee ""`), then `bd update <plan-id> --claim`.
