---
name: plan-verdict-bead-also-ask-dropped
description: A verdict-bead ask written as a trailing "Also ..." got skipped (E530 bundle score); write it as a numbered gate item
metadata:
  type: feedback
---
Asks on a Referee bead must be numbered gate items, never a trailing "Also ...".
**Why:** pcb-grj9j (E530) closed with no bundle score although STATUS/notes said "Also autopsy.py bundles v70 v v69"; the main-bet pick depended on it.
**How to apply:** when a score bead must produce a measure the next PLAN decides from, append it as "gate item N (not optional)" and name the comparison; if it is the decision input, also give a builder diag the same measure offline (E542).
