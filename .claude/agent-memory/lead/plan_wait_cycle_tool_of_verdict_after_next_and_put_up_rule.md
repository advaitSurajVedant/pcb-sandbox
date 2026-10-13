---
name: plan-wait-cycle-tool-of-verdict-after-next-and-put-up-rule
description: PLAN beside a live scoring job, third wait cycle in a row - the Referee's free step goes to the tool of the verdict after next (a tool bead that "rides on the verdict step" gets its own step), my choice rule between two candidates is fixed before their remaining runs, a human acceptance arrives as an RFC status commit with the patch still unapplied
metadata:
  type: feedback
---

When a scoring job is still live at the PLAN and the tool of the very next verdict is already frozen, the Referee's free step
goes to the tool of the verdict AFTER it, before any report-correction bead, even if my last PLAN named the correction bead.
PLAN c20261012-214333 (job of fr-keepout-v23 live; pcb-9hh6 part 1 lifted to a step of its own; pcb-kjca moved back).
Extends [[plan-wait-cycle-split-screen-and-stored-off-side]].

**Why:** a verdict tool written after all runs exist leaves its open points to be ruled on with the scores in view; a
correction of report sentences changes no decision. One run of the search on place-v2 was already known (+.0106 against
placement-v4, margin .01), so every rule fixed one cycle later would have been fixed with two more runs in view.

**How to apply:**
- `ls -lt scoreboard/tools` against the ORDER line: for each verdict still due, is its tool there? Then `bd ready`: a P2
  tool bead that says "inside the next verdict step, no step of its own" is the free step's item; lift that sentence in a
  note, raise it to P1, and send the Referee there from the note on its in-progress bead (it reads that bead first).
- Spec of such a tool step: the old tool with its sides as arguments; a REGRESSION that reproduces a published verdict key
  for key from stored rows; made-up cases with expected words (my rulings become cases); which rows may be opened and which
  not (none of the candidate whose verdict it will write); sha256 freeze and a lettered list for me. One item per step:
  if the exit code appears meanwhile, the verdict is NOT started in the same step.
- A choice of mine that will hang on a comparison (which of two candidates is put up for promotion): fix the rule at this
  PLAN, say which data are already known, and ground it in program.md's own thresholds (put up first the one that would
  end as champion = the Gain rules with the other's runs as the bar). Write it on the scoring bead and in Next.
- The comparison mode of a verdict tool gets its own key (comparison_gain), never line_gain, so no reader takes it for a
  line verdict.
- A human acceptance of a request with a ready patch shows only as a commit "human: request accepted" that flips the RFC's
  status line (session-start line "open RFCs: 0"); STATUS.md has no message. Check `sha256sum` of the human's file against
  the hash the patch was made from: unchanged = not applied, say so in plain words in the [human] line (what they still
  have to do, with the patch's file name), flip the Risks line's prefix by exact-string replace, and order the page refresh
  for when a new report exists.
- Cost: about $1.9 of $4, 22 calls. Bash refuses `$VAR` in a chain ("simple_expansion") and an inline Python heredoc with
  braces and quotes: Write the script file first, then run it.
