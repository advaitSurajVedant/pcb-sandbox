---
name: review-fix-trial-handoff-numbers-from-first-attempt-and-fallback-rule-two-sided
description: REVIEW of a builder's second fix version (word FIXED after two attempts) beside a Referee cross-check of the builder's counting tool whose second word corrects a one-sided sentence of mine to the human
metadata:
  type: feedback
---

REVIEW c20261013-174018: fr-keepout-v25 (word FIXED, 58 -> 0 thin pieces, C 947 -> 965) and the Referee's patched
scorer on the builder's 18 stored boards (Word 1 AGREE, Word 2 C-DIFFERS). Nothing scored.

1. Recount the per-board rows, not only the sums, and compare them with the handoff's per-board line. Here the
   handoff's sums were the final table's but its per-board numbers were a FIRST ATTEMPT's (a kept `_attempt1_*`
   folder with its own table.tsv). **Why:** a builder that needed two attempts writes the handoff from mixed tables;
   the sums pass, the rows do not. **How to apply:** when a trial folder holds an attempt subfolder, sum its table
   too and see which numbers of the handoff it reproduces; put the right rows in the review file.
2. Split a summed gain by "did the switch act on this board". The router log carried a counter of what the switch
   changed (wires widened per board); boards with 0 are a free route-to-route control (here +4 and -1 on two such
   boards, so +3 of the +18 was spread). **How to apply:** ask for such a counter in every default-off switch's
   record; read it before calling a sum a gain.
3. A word rule for a fix that EDITS FINISHED COPPER (widening after routing) needs a cost clause on the other
   error types, read by the scorer, not only "thin pieces and closed connections". Mine had none; the function's
   own comment said clearance was left to the cleaning stage. **How to apply:** in the task, add "errors of other
   types on the new side not above the old side" or order the Referee's stored-board read in the same PLAN.
4. A "same bytes with the switch off" test that I ask for comes back as a source-text check (constant is False,
   guard line exists). Say so, read the diff myself (every new statement under the guard), and do not call it
   tested. Related: [[review-option-trial-scored-by-todays-scorer-and-default-off-diff-read]].
5. A sentence to the human of the form "the fallback is the laxer rule" is a two-sided claim. The Referee's
   cross-check measured both directions (stricter on 2 of 9 boards, laxer on 4). **How to apply:** before telling
   the human what a default costs, order the measurement with the reversed condition too ("is anything refused in
   the fallback that the full rule keeps"); correct in the [human] line itself with a dated CORRECTED mark, keep
   the old tail verbatim in the review file.
6. My guess of the cause class in the task (DSN-WIDTH) was wrong (FREEROUTING). Labelling it "my guess, not a fact"
   and asking for the cause table first kept the step from building the wrong fix. Keep doing that.
7. Mechanics: STATUS.md and the ledger have lines of thousands of characters; edit them with one Python script of
   exact-string replacements (each old string asserted to occur once, line count asserted <= 60) and append the
   replaced lines verbatim to the review file from the same script. Shell one-liners with awk/braces are refused
   by the command parser here: write a small script file instead. Untracked `.bashrc`, `.gitconfig`, `.claude/*`
   entries in git status are the sandbox's device stubs, not files of mine. Do not `cd` into the memory folder:
   the working directory moves there and the next memory Write is refused as a sensitive file.

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [REVIEW of a second fix version (two attempts) beside a cross-check that corrects my one-sided sentence to the human](review_fix_trial_handoff_numbers_from_first_attempt_and_fallback_rule_two_sided.md) — handoff rows from attempt 1; split a gain by the switch's own counter; cost clause when a fix edits finished copper
