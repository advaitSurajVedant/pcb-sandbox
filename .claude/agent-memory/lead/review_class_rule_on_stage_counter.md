---
name: review-class-rule-on-stage-counter
description: REVIEW of a replay table whose class rule (mine) summed a stage's own counter; recount by the DRC count per replay, and what to fix in the next spec
metadata:
  type: feedback
---

A class rule I fix in a [measure] spec must count the thing the decision is about (open connections by KiCad's DRC after the stage, per replay), never a stage's own counter that I have not read.

**Why:** pcb-sw8s (2026-10-11, the fallback's island search, 42 boards, 5 + 5 replays at 30 s). My rule was S = sum of the stage's `added`, REACH when I > S. `added` is the pairs of every kept batch (a batch of 8 is kept when the score improves at all): karabas-nano read 0 -> 40 and was 1 connection per replay. The class word came back REACH 3 / HARM 0 / SAME 39 and my recount agreed on every row, yet by the unconnected count after the stage 5 more boards moved in 5 of 5 replays, 2 of them the wrong way (AzizLight: stock closes its one open connection, the island copy never; class SAME). The PLAN had tied a fix version to the word REACH, so the letter was met by a weak measure. Second miss: my 30 s deadline bound on 17 of 42 boards (one batch only), and the builder's 90 s supplement turned 4 boards to HARM.

**How to apply:**
- At the PLAN, before fixing a class rule: rg the function that writes the counted field and read its `+=` line; define the class per replay on the DRC triple after the stage ("fewer open in at least 4 of 5", "more open in at least 4 of 5"), with HARM also on any board that loses its last open connection.
- Set the replay deadline to what the stored record had left (here about 245 s), or order 2 boards at both deadlines first; a short deadline measures the time cut, not the path.
- At the REVIEW: agreeing with the builder's table is not the end. One python file over the row files that prints, per differing board, `added/unconnected/errors` for every replay of both sides (runs/lead/review-072854/per.py) shows it in one call; say "the rule was mine" and leave the decision to the PLAN.
- Load readings beside a live Referee job: rg the morning's lines of runs/state/load.tsv (its last column is per CPU, so pinned work shows on its own CPUs) and put them in a bd note on the scoring bead.
- Related: [[review-routed-trial-and-reach-count]], [[review-stored-rows-verdict-and-unmeasured-reach]].
