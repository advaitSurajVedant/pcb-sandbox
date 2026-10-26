---
name: plan-fix-clears-named-conflict-but-count-falls-switch-bet
description: When a fix removes the conflict a diagnose named (E135 clearance drops 58->2) but the stage's laid count falls (47 vs 69/83), the conflict was a symptom; take the pre-ruled stop and move the bet, don't chase the new leftovers
metadata:
  type: feedback
---
A fix that clears the exact conflict the last diagnose named yet lays fewer connections means that part was not the binding one
(E135: ribbons shifted off the pad row, clearance drops 58 -> 2, ribbon conns 67/91, but bus core laid 47 of 249 vs 69/83).

**Why:** six bus-core fixes in a row (E091/E104/E130/E131/E133/E135) each cleared their named part and the core count never rose; chasing the next leftover (walls_off 33) would be a 7th.

**How to apply:** take the pre-ruled stop at once; open the directive's other idea as the new main bet (E136 via-free first pass on PSLab/karabas, D008+D002 relinked by `directive read --exp`), with why-new naming how it differs from the closest failure (E080 split layers from straight lines before routing; E136 routes first with vias forbidden). Lead plan scripts now write a marker file and exit if it exists (see [[plan-lead-script-never-rerun-side-effects]]). The exp id comes from `lab.py exp list` matched by title, not from the exp new output (it lists similar ids).
