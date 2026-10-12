---
name: plan-end-block-at-step1-and-yardstick-legality
description: PLAN that ended a two-step exploring block at step 1 (its step 2 could not change the consequence), fixed a load rule for a floor run before its data, and found that the "next target" I had named was a yardstick whose legality was unread
metadata:
  type: feedback
---

Before a reference result (the human placement's route) becomes a method line's target, check that the reference
is legal by the suite's own rules on the boards that carry the gap, and measure the gap against the promotion
candidate, not against the line's own best.

**Why:** at PLAN c20261012-034952 the target I had named one PLAN earlier ("boards where the human placement is
left with far fewer open connections than placement-v4's") shrank from .0286 to .0163 mean T2 once the search's
best was the base, the human placement failed P0 on 12 of the 16 gap boards, and all 4 boards it completed sat on
a P0-failing placement. Two closed beads (pcb-lx9l NO-FEATURE, pcb-ypc4 ROUTER-BOUND 17 of 22) had already measured
the pair; I found them only after writing my own count.

**How to apply:**
- `bd search "<the reference's name>" --status all` and `ls scripts | rg` come BEFORE any count script
  ([[plan-method-step-after-diagnosis]]); read the close reasons with `bd show <id> | sed -n '5,9p'`.
- Stored joins for place-v2: runs/lead/plan-023343/cond.tsv (35 boards: open_a, open_b, open_r1, open_r2, ref_p0,
  reading), cond2.tsv (search_left), runs/lead/plan-012935/clusters.tsv (CLEAN / OPEN per board). Under
  placement-v4 every not-clean place-v2 board is not clean by open connections (14 clean, 21 open).
- Ending a two-step block at step 1 ([[review-two-step-block-word-settled-after-step1]]): `bd close` by the lead
  with the reason, a History line that names the departure from the Shares block form, the share actually given,
  and no block word. The count stays where step 1 left it.
- A load rule that re-routes a LOADED wave is safe only if the choice is made by load readings alone and the
  set-aside rows are not read first; say so in the note, and give the rule a "not whole" exit so it settles.
- Cost traps this session: `cut -c` limits columns, not lines (an indented JSON dump printed 100 lines; use
  `head -c`); `for f in ...; do ... $M/$f` is refused (simple_expansion), and a `cd` into a memory or runs folder
  sticks as the working directory for later calls.
- One go.py (asserts first, bd through subprocess lists, bead id kept in bead.txt so a second run does not create
  twice) did create, close, note, STATUS, ledger, archive, handoff, memory and checklist in one call.
