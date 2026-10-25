---
name: plan-lever-list-and-e077-ceiling-output-path
description: lab.py exp new --lever accepts only core/learn/finish/group/place/fr-wrapper/scorer/data/infra/diagnose ("router" refused); e077_ceiling jobs write runs/builder/e077/<tag>.json
metadata:
  type: feedback
---
`lab.py exp new --lever router` is refused (nothing created; check `exp list` before retry). Levers: core (our own
router), learn, finish, group, place, fr-wrapper (frozen), scorer (frozen), data, infra, diagnose. Our-own-router
work on part of a board (e.g. power trunks before Freerouting, E095) = core.

Jobs launched through router/e0NN_launch.py that call `router.e077_ceiling --tag e0NNrun` write per-board rows to
runs/builder/e077/e0NNrun.json (board, arm, opens, shorts, errors), not runs/builder/e0NN/. Read that file for the
per-board rule; gpu-run out.log only has arm totals.

Aleste (2/3 of all opens) is a 2-layer through-hole board, 0 zones: pours don't apply; designer used 1041 vias.

**Why:** cost 3 calls in PLAN 20261024-185128 (E092 read, E095 create).
**How to apply:** pick the lever from the list first; for an e077-style job, go straight to runs/builder/e077/.
Related: [[plan-job-ended-rule-clear-lead-reads-and-stops]].
