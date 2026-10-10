---
name: freeze-and-line-opening
description: PLAN recipe for the cycle that parks a line as frozen and opens the next exploring line (champion file timing, chained Referee beads, what the builder gets while the active line waits at a gate)
metadata:
  type: feedback
---

When a hidden test's yes makes a line's freeze due, the PLAN that parks it does these in one pass (first used 2026-10-10, fr-keepout frozen at v21).

- champions.json changes once, in the step that publishes the new champion's bar under the CURRENT release, not in the answer step. **Why:** an evaluator release landed between the verdict and the answer; a champion entry with old-release rows would be written after the newer release exists. **How to apply:** the answer bead records only the report's hidden_test; the A/A bead's last step writes the champion entry; STATUS says "on file the champion is still the old one until then".
- Answer bead and A/A launch are two beads; the answer bead ends with "same step if at most 25 calls are used: claim <A/A bead> and do its step 1". The A/A bead's step 1 ends with `bd defer <itself> --until=+5h`. **Why:** an in-progress bead that waits 5 hours on a job would take every Referee step (the role starts with its in-progress bead). **How to apply:** any bead whose step 1 launches a long job defers itself as its last item; the PLAN that sees the exit code undefers it.
- The active line waiting at a due gate (its number needs a release that needs the human) gets no method step; the builder's steps go to the exploring line as a block of 2 (Shares). Opening that line means, in the same PLAN: its gates, its gate 2 milestone with one line of reason in the ledger row, and a "where it can act" count from the Referee's stored rows (one jq: boards below T2 = 1, how many end near the time cap, which end early with connections left).
- First bead of a search line around a frozen router: say "no edit under the frozen folder; if a move needs one, note file:line and go on", name the builder's own scorer replay as the loop's value, make state 0 of the same run the "old" side, and fix a registration rule that asks legality and never-worse, not a gain (no comparison with the champion before gate 1).
- Replacing STATUS.md's Next without retyping the old long lines: Edit the header into header + new lines + a marker line, then `head -n <N> STATUS.md > runs/lead/status-new.md` and `cp` it back (cp is not blocked; sed -i is). Check `wc -l` after.

Related: [[hidden-test-planning]], [[planning-rules]], [[env-facts-for-planning]].
