---
name: plan-owner-exp-slot-lost-on-followon
description: Owner-made experiments don't count toward the 3-open cap; when the owner's main bet ends, the lead's follow-on does count, so stop a scoring one (verdict still works on stopped exps)
metadata:
  type: feedback
---
lab.py's cap (MAX_RUNNING 3) skips experiments with by == "owner" and lever diagnose. E209 (main bet, owner-made) ended at 3/3 lead exps open (E203, E208 scoring, E212 planned); `exp new` for its follow-on E213 was refused.
**Why:** the main bet can't wait 6-12 h for a Referee verdict to free a slot; `lab.py exp verdict` sets status done on a stopped experiment too (lab.py ~455), so stopping a scoring exp loses nothing.
**How to apply:** before stopping an owner-made experiment, count the lead's open ones; if 3, stop the scoring one with the least directive weight (lesson: "stopped for a slot, verdict still recordable"), and append a note to the Referee task to still score and record it. Related: [[plan-owner-precreated-exps-link-and-fold-launch]].
