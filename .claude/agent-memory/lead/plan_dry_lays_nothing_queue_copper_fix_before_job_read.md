---
name: plan-dry-lays-nothing-queue-copper-fix-before-job-read
description: When a hand-off dry run shows the new core lays ~0 wires, the running job only tests the fallback; spec the "make it lay copper" fix now (job read as PART 1), behind the other bet's ready step
metadata:
  type: feedback
---
A plan-following hand-off dry run reported bundles "laid" 16/18 but wires_laid 0 on 2 of 3 boards (lane drawer needs >= 4 corridor cell sides; whole-bundle drop on one failed pad stub). The launched job then mostly measures Freerouting alone.

**Why:** waiting for the job read to discover "core laid nothing" wastes a main-bet step; the dry json already says it (check wires_laid / conns_closed, not bundles_laid).

**How to apply:** at PLAN, read the dry json's wires/conns columns. If ~0: spec next main-bet step = PART 1 read the job (register only if gate met), PART 2 lay the unlaid connections one at a time in their corridor, with a dry2 laid-share gate; Referee relaunch task blocked-by it and conditioned on the gate. Also: the Bash hook refuses `$(...)` ("simple_expansion"); write specs with Write, then `bd create --body-file ... --silent` in separate calls. See [[plan-router-script-launch-by-referee-same-cycle]].
