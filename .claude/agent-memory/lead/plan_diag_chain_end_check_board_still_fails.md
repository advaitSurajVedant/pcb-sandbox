---
name: plan-diag-chain-end-check-board-still-fails
description: After a long diag chain on one board (E489-E496 Aleste), check the newest scored autopsy still lists that board; Aleste was absent from v65's
metadata:
  type: project
---
At the end of the Aleste bus-seed chain (E489-E496, 8 exps) the v65 autopsy (50 boards, 7 unclean, 3 runs) had no Aleste at all; v65 e14 is "broken" in scoreboard/evaluated.txt. Nobody had checked whether the scored router still fails the board the chain was about.
**Why:** a chain can keep diagnosing a plain-arm failure on a board the scored router no longer has (or never ran).
**How to apply:** before the 2nd diag on one board, confirm it is in the newest scored autopsy's unclean list; when a chain ends, move to a board the autopsy lists (E497 120-channel: 12 straight same-row opens, 0-crossing split). Don't extend an over-budget diag whose call is in; hand the leftover question to strategy. Related: [[plan-main-bet-ended-diag-before-strategy]].
