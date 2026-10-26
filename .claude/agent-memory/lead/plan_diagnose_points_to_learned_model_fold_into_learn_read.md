---
name: plan-diagnose-points-to-learned-model-fold-into-learn-read
description: Diagnose exp at its last step says "rule can't, a learned model should" while the learn bet is open and the cap is full → stop with lesson, put the follow-up as a proposed next step in the learn exp's read task notes; refresh the directive plan (lab.py directive read needs --reading AND --plan, --note alone is refused)
metadata:
  type: feedback
---
E144 (2/2) found the order test barely beats the base rate (precision 0.18-0.21 vs 0.16) and named a learned finder as next; E145 (learn bet) was open, cap full.
Did: `lab.py exp stop E144 --lesson` with numbers; `bd update <E145 read> --append-notes` "if it passes, propose s6 = second label (E144's side-by-side), don't build in this step"; RFC got an update section pointing at the ready patch.
**Why:** a new learn exp would break the cap and repeat the learn line (20 without gain); folding keeps the idea tied to evidence the read produces.
**How to apply:** `lab.py directive read D<n> --exp E<n> --reading "<same reading>" --plan "<new plan>" --note "..."` to refresh an existing directive's plan; `--note` alone fails. Related: [[plan-cap-full-main-bet-needs-slot-fold-directive]].
