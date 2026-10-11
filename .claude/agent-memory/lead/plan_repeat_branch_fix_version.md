---
name: plan-repeat-branch-fix-version
description: PLAN when a builder trial's pre-fixed rule reads REPEAT and the repeat cannot settle it (fr-keepout clearance trial, 2026-10-11); how to order a fix version of the frozen router as a written departure, and what the spec and the Referee bead need
metadata:
  type: feedback
---

Rule: when my own pre-fixed rule lands on a branch that cannot change the blocking reading, do not order the empty repeat and do not quietly reread the rule. Decide at the PLAN, write "departure from my rule, after the data" in STATUS Now, the ledger History and the builder's spec, and say what guards it (the Referee's whole-suite run against the bar, the hidden test).

**Why:** PLAN c20261011-050054. The trial (pcb-ll1p) read REPEAT because one board of the side class (Aleste-520EX, equal margin) read HARMS, and REPEAT re-routed the main class only. The candidate that follows the mechanism treats the main (strict) class alone; on the side class it writes the old DSN, so the blocking reading is about a treatment the candidate does not apply. On the strict boards the three FIX clauses held. See [[review-routed-trial-and-reach-count]] and [[plan-routed-trial-for-handoff-reading]].

**How to apply:**
- A fix to the frozen inner router is allowed as "a fix the other lines need" when a placement-suite board stays open for that cause (name the board). It is not a reopen; the step counts on fr-keepout at the version's Referee result.
- Spec form that kept the pin safe: a command-line switch that is OFF by default (v21 byte for byte), never an environment variable (the Referee's harness passes only the registered command). eval/e2e.py builds the pin's router from the pinned commit, not HEAD (PIN at line 40-48, tree at 116-131), but the placer and the search at HEAD may call HEAD's router: the builder's first rg is who calls router.fr_keepout and who reads router/candidates/fr-keepout.json.
- Checks to write in: tests with a "fails without the change" line; the class list computed with the version's own function over the stored v21 inputs and DSNs must equal the trial's list on each suite (else STOP); one route per treated board with a DSN diff against the trial's raised-arm DSN (path line only); one default route whose DSN equals the stored one.
- "One change" means the measured arm exactly (same value, same clearance types). List the untried variants under OUT OF SCOPE.
- The bar the verdict needs: undefer its bead and set it in progress (the Referee starts with its in-progress bead; bd claim ignores priority), with an inline note that states my decision on any open choice in it. The scoring bead carries a guard as item 0 (version registered, bar on file, release unchanged) instead of a dependency, the re-run set fixed by board name, and a NOT IN THIS BEAD list (champions.json, hidden test, pin).
- Tell the human in Next what a yes will cost them (a hidden-test run out of the month's budget, a pin release, new A/A runs) before the verdict, not after.
- Bash: I ran one `cd <dir> && cat` and the working directory moved for the next call; use absolute paths only. STATUS insert of one Now line plus a new Next = head -6, note file, sed -n '7,55p', next file, cp (check wc -l is 60).
- Cost: about $2.0 of 4 in 27 calls. The bodies of both beads went through Write + bd create --body-file.
