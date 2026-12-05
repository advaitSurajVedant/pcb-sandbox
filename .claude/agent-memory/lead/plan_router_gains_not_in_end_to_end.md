---
name: plan-router-gains-not-in-end-to-end
description: Main slot empty with all hard-board levers closed; the end-to-end set still used the October inner router, so the router gains had never been measured on the goal metric
metadata:
  type: project
---
When every hard-board routing lever is closed and the main slot is empty, check what router the end-to-end (placement) set runs before picking another routing idea. On 2026-12-05 `scoreboard/champions.json` showed place-v2-rs2's inner router was still fr-keepout v40 at 300 s (19/35 clean) while v70-v74 were ruled gains on the router set; E307 had already shown all unclean placed boards fail on routing completion. → E575 (v40 v v74 on kept layouts).
**Why:** the goal is end to end; router-set gains that never reach the placement set do not move the headline. Also: I wrote "nobody split these failures" before `exp new` printed E307 as related; the strategy note had to be corrected.
**How to apply:** at a strategy step, read champions.json inner_router for the placement suite, and run `exp similar` on the diagnosis claim ("never measured") before writing it into the note. See [[plan-exp-similar-matches-words-not-acts]].
