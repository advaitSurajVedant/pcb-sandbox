---
name: plan-version-input-must-be-committed-per-board
description: A version that reads a per-board input file through a global env path into gitignored runs/ cannot be scored (E329 v59, 11-04); check before handing it to the Referee
metadata:
  type: feedback
---
Before a version goes to the Referee, check how it finds any extra input (trunk plan, model, list): it must be committed (data/ or router/) and picked per board by the router itself.
**Why:** E329 v59 read E322_TRUNKS = one path to runs/builder/e329/.../kept.json. runs/ is gitignored, and eval/jobs/aa_runs.py runs a release commit in a worktree with ONE env for all 56 boards, so the screen would have given Aleste's trunks to every board (or found no file). Caught at PLAN 11-04; cost one extra builder step (pcb-f6ugk -> v60).
**How to apply:** at the PLAN that sees "version registered", rg the version map's params for env names holding paths; if any, spec a "make it scoreable" step before the Referee bead. Also: `lab.py exp budget --add N` adds to the budget, not to the steps done (E329 5/4 +3 = 7, not 8): add enough for every step left including the read. See [[plan-judge-variant-against-champion-not-parent]].
