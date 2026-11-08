---
name: plan-split-on-arm-board-recheck-on-scoring-lineage
description: A blocker split measured on a side arm's board (E441 on E322 lay) must be re-run on the scoring version's own trial run before specifying a version (E442 on v65/E398 s2)
metadata:
  type: feedback
---
E441 split Aleste opens by trunk-blocker count on E322's shared-gap lay (125 open), but the version under scoring (v65 = v64 + trunk cut) is a different trunk set. Its own trial (runs/builder/e398/s2.tally.md) had Aleste only 2 trunk-blocked, karabas 14. So the split was reopened as a 1-step diagnose (E442) on that run.

**Why:** a cause split on the wrong lineage can pick the wrong next version (tune cut vs ribbon room).
**How to apply:** before turning a diagnose result into a core version, check the scoring version's builder tally (runs/builder/e<N>/s*.tally.md) and run the same split there; cap full → it's a no-job diagnose.
