---
name: review-trial-inside-pin-range-and-request-prediction
description: REVIEW of a K-vs-control search trial whose word came out MIXED, beside a Referee measurement that corrected a count in my own request; what to fix in the spec at the PLAN
metadata:
  type: feedback
---

Three rules from REVIEW c20261011-162843 (pcb-xbj1 step 1, pcb-n1bx).

1. A trial that compares settings through `python -m router.search` re-runs the pin for state 0 in every run, and the
   pin's state 0 differs between runs (ThinkerShield 1 to 3 open, deskbot 0 or 1 across the trial and v21's c1-c3).
   **Why:** the K = 1 / K = 3 difference on both "worse" boards was inside that range; deskbot ran identical sets in
   both settings and split 2 / 2, so the word MIXED carried no information about K.
   **How to apply:** at the PLAN read `tiers.detail.unconnected_legal` of each trial board in all 3 stored runs
   (one jq with input_filename); pick boards whose counts agree, or order both settings to start from ONE stored
   state 0, and ask for the per-move table (nets, ripped, before, after), not only final counts.

2. A set rule "the K nets with the most copper in the corridor", nested, puts the plane net (GND) into every
   multi-net set. **Why:** every K = 3 set with a second net ripped 67-91 items and ended at 4 or 7 open; the set
   v1 kept (own nets + one signal neighbour, 14 items) was never tried. The rule was in my spec.
   **How to apply:** before fixing a set rule, read the earlier version's kept moves in stored `out.moves.jsonl`
   (`jq -c 'select(.kept)'`) and write the rule so those sets stay reachable; rank zone/plane nets last or out.

3. When my request predicts what an option reads on the null lines, compute it per line with the bar that line
   uses. **Why:** I counted "one of six still fails under A" from the 3-run flip set; with a 2-run bar a flipping
   board can look steady (cat-trainer), so two fail. Own-bar lines hold under a leave-out option by construction;
   the fair read is the one-left-out lines.
   **How to apply:** check2.py in runs/lead/review-170800/ recounts a leave-out option from the runs' `clean_pass`
   without eval.compare; run that arithmetic BEFORE writing the count into a request. A wrong figure already in
   front of the human is corrected by a marked lead note at the request's end plus the [human] line, never silently.

Mechanics that worked: check.py + check2.py + apply.py by Write, one run each; `bd note <id> "<text>"` with plain
text; `echo "====="` fails in zsh (use dashes); a command with a shell variable (`f=...; ls $f`) is refused; awk with
a comparison in a pipe needs approval, `head -25 | cut | cat -n` passes. See [[review_opening_rule_read_and_null_measure]]
and [[plan_issue_branch_time_left_check]].
