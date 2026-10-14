---
name: review-option-trial-scored-by-todays-scorer-and-default-off-diff-read
description: REVIEW of a builder's routed trial of an option the human is choosing (sum words per subset, consequence fixed in the spec) beside the first half of a run whose Referee rulings rest on "default off, not checked by me"
metadata:
  type: feedback
---

REVIEW c20261013-120748: the 4C trial (20 boards, one route each) read R FLAT, L BETWEEN; the Referee routed half of
run 1 of joint-search-v3 and left three recorder rulings.

Recount the sums from the stored rows, carry out the consequence the spec fixed even when the data make it
unattractive (put the cheaper form to the human, keep my pick and name its cost), and say what today's scorer does
not punish in a trial of a rule that is not released yet.

**Why:** the trial's T2 came from today's scorer, which removes no track for its width, while the option's own rule
(2A) would remove the 47 thinned nets: the sums overstate the option. My spec counted THIN-AFTER on the trial side
only, so "the raise makes the router thin" had no control. L's word hung on one board (+.326 of +.305 summed).

**How to apply:**
- A trial of a rule change: the spec needs (1) the count of what the new rule would remove on the trial boards and
  (2) the SAME count on the stored side at today's input. Without (2) write NOT CONTROLLED, mine, and order the
  no-routing count at the PLAN.
- A sum word over a subset: print the top 4 per-board deltas and the sum without the largest; put "carried by one
  board" into the spec's words next time, before the data.
- A ruling that says "off by default by the builder's word, which I did not check": read `git diff -U0 pin cand --
  <folder>` myself (156 lines = one call). Look at the removed lines first: each must survive in the off branch.
  Call it a code reading, not a test by output.
- A closing check that cannot hold for a new version: accept "informational" only with the expected differing
  boards fixed on the bead before any record is read.
- Human facts line: add an item to the existing facts line instead of a new [human] line (Next stays at 15).
- Shell: heredocs holding braces with quotes, and `echo "== x"`, are refused and each refusal cost $.13 to $.18:
  Write every script to runs/lead/<review>/ and run it. STATUS is 80 KB: never Read it; edit by a script with
  idx(prefix) and count asserts, `--dry` first.
- Cost: $2.3 of the $4 cap, 13:55 to 14:05. Related: [[review-input-table-recount-and-trial-word-side-condition]],
  [[review-half-run-split-over-two-steps-and-page-for-human]], [[plan-apply-runs-rule-and-option-preview-from-stored-placements]].

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [REVIEW of an option trial scored by today's scorer, beside "default off, not checked" rulings](review_option_trial_scored_by_todays_scorer_and_default_off_diff_read.md)
