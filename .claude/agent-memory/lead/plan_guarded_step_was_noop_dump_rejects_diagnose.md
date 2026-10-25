---
name: plan-guarded-step-was-noop-dump-rejects-diagnose
description: When a fix guards a step that turns out to change nothing (E109: smoothing merges only collinear cells), stop it and open a diagnose that dumps each reject's offending segment before the next fix
metadata:
  type: feedback
---
E109 guarded the bundle mover's path smoothing against vias; the result was identical to the unguarded run (9 of 62),
because lay._simplify only merges exactly collinear cells. The builder named two other suspects (search grid coarser than
via clearance, pad-end segments) but had not measured which.

**Why:** a second guess-fix (E107 hard walls, E109 smoothing) each cost 2 steps and moved nothing; the finish lever was
14 in a row without a gain.

**How to apply:** stop the exp at its budget, open a diagnose (budget 2, doesn't count in the cap) whose change is a
default-off dump switch (one row per reject: segment index first/last vs mid, gap vs required, cell size) and whose
check pre-rules which fix each count picks (E110, 10-25). Re-link the directive with `directive read --exp <new>`;
close the dead "score if registered" Referee task. See [[plan-diagnose-reading-new-exp-fold-second-directive-measure]].
