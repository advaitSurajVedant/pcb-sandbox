---
name: plan-send-verdict-and-walk-promotion-conditions
description: PLAN that sends a verdict from stored rows and orders the promotion-reading tool before the verdict is known; walking section 6's conditions against published facts showed condition 1 (T1 = 0 on every board) fails for both candidates, which gave the idle builder its target
metadata:
  type: feedback
---

Before any promotion question is planned, walk the promotion rule's conditions one by one (eval/PROTOCOL.md section 6, conditions 1 to 5) and write beside each the published fact that decides it, or "unknown".
**Why:** at PLAN c20261013-080230 I wrote a control for the new promotion-reading tool ("the grid against itself must read inconclusive") that was false: the grid fails P0 on some boards = T0 failure = condition 1 fails = decide() rejects. Checking that sentence showed the larger miss: condition 1 needs T1 = 0 on every board of the candidate, and placement-v4's NavigationThing rows on place-v2 read T1 1 or more in 3 of 3 runs (the Referee's count of pcb-x3di, in Results for a day). I had planned promotions, a put-up rule and a hidden-run rule for two versions that section 6 most likely rejects, and for three PLANs gave the builder "no task with a target" while the target (the short, lowest unmet tier; its fix placement-v6 already registered) was in my own STATUS.
**How to apply:**
- A condition known to fail is (a) the builder's target, as a measure with a fixed word and consequence when the version step is not yet certain (is the search's T1 board the inherited contact; does the fix's switch reach the search); (b) a guard on the hidden-test budget: no call for a version before the section-6 reading says promote; (c) a reason to re-order the Referee's queue (the scoring of the one version that removes the failure is the long pole).
- The promotion-reading task is written BEFORE the verdict (sides, role, loader by blob id, control, what is not written), and blocked mechanically: `bd dep add <new> --blocked-by <verdict bead>`; check it is absent from `bd ready`.
- A control "A = B" on real champion rows: derive its expected word from every condition (the champion's own T0 failures make reject-through-condition-1 an expected word); stop only on promote or on a failed condition 2, 4 or 5.
- Readiness of a verdict step without reading a row (check.py): tree diff since the Referee's last commit, the tree rule's read('HEAD'), the frozen tool's and helpers' sha256, existence of bar, noise file and run reports, run_id keys, no rules record, no live job. Rule where cfg and rules files live (committed, not under runs/).
- A sentence quoted from "each run report": verify per run (run 1's Results line lacked the phrase the other two had); write which I verified.
- Do the conditions walk FIRST: found late, it cost a second apply script (apply.py, then apply2.py with replace-once edits of the bead text, STATUS, plan file and handoff). Scripts: runs/lead/plan-080230/st.py, look.py, check.py, apply.py, apply2.py, fix.py (17 calls, about $3.2: over budget for a PLAN).
See [[review-release-step-taken-back-suite-tests-read-live-tree]], [[plan-last-hidden-run-two-uses-rule-keyed-to-pending-verdict]].
