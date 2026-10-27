---
name: plan-time-gate-fails-use-preapproved-raise
description: When an experiment's gate fails only on the per-board time budget, check program.md's pre-approved time raise (8.2 third bullet, 6 s/conn) before inventing another split or pick
metadata:
  type: feedback
---

E160 (v40 first, via-free plan in leftover time) failed its step-1 gate only on time: v40 uses its whole e13 budget on the
boards it leaves open (PSLab 995/977 s, 120ch 725/707, Aleste 4939/4916, karabas 1835/1817), plan needs ~665/485 s more.
Five earlier forms (E148, E154, E155, E159) failed at a pick or a time split. program.md "Approved by you (8.2)" third
bullet lets the Referee raise to 6 s per connection (max 4 h) without asking when boards end at their ceiling with
free-path opens. → E161: v40 keeps its e13 stage times (shares of the 3 s budget), plan only in the added half, keep better;
referee task pcb-ke52 to check the condition and cut the release.

**Why:** the owner's D011 says "not enough time should not be an issue right now"; splitting a fixed budget failed 2x.
**How to apply:** if a gate fails on time, read runs/builder/*/s1-style per-board time-used vs budget; if boards end at the
ceiling, use the pre-approved raise (Referee task) instead of a new split. Keep the old version's stage times fixed so its
clean boards stay byte-identical (a doubled budget doubles every stage share otherwise). Related: [[plan-split-budget-fails-pick-before-routing]].
