---
name: plan-owner-precreated-exp-and-tasks-link-dont-duplicate
description: PLAN with several new directives where the owner already made an experiment or beads for some (pcb 8.1 E079, pcb-c0hx, pcb-gans) -> link them with --exp, new exp only for the uncovered one
metadata:
  type: feedback
---
When a batch of new directives arrives with a release (pcb 8.1, 2026-10-24: D007-D010), the owner may have pre-created
the experiment (E079, "already carried out by" in the brief) and its beads (pcb-c0hx builder, pcb-gans referee cards).
Link those with `directive read D<n> --exp E<n>`; don't make a second experiment or task for them (see the E077/E078
duplicate). Spend the free third slot on the directive nobody covers (D008 -> E080). Directives about a model's score
or its card (D009, D010) link to the open learn experiment and get appended to its read task (`bd update --append-notes`).

**Why:** a duplicate costs a stop and a budget fix next PLAN; owner beads already carry exact specs.
**How to apply:** `bd list -s open` before creating; check each new directive's "experiments" field in `directive show`.
Related: [[plan-brief-duplicate-experiment-stop-empty-one]]
