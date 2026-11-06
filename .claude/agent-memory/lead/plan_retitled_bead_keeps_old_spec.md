---
name: plan-retitled-bead-keeps-old-spec
description: A bead retitled for a new experiment (pcb-x3ova, E389 → E395) kept the old experiment's description; the builder skipped it for a cycle
metadata:
  type: feedback
---
When a bead is reused for a new experiment, bd update with a new title leaves the old -d body in place. pcb-x3ova was titled "[E395] launch 3-run gate" but its body was E389's 6-setting spec. The builder took the other ready task for a cycle, and E395's launch slipped from 11-06 03:39 to 03:43 or later.
**Why:** a fresh builder follows the description, not the title. A body that contradicts the title stalls the task or sends the builder to do the wrong thing.
**How to apply:** at PLAN, run `bd show` on every ready builder bead that the plan relies on. Whenever you retitle a bead, rewrite its -d in the same command.
