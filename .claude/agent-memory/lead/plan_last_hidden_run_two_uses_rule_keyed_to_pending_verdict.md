---
name: plan-last-hidden-run-two-uses-rule-keyed-to-pending-verdict
description: PLAN (resumed after a usage-limit cut that had changed nothing) where the month's last hidden-test run is wanted by two promotions, a router fix that could go now and a placement method that waits for a pending verdict; the rule keyed to that verdict, the human's earlier answer read verbatim, the fix's end-to-end worth sized from the builder's replay table
metadata:
  type: feedback
---

PLAN c20261012-224516 (2026-10-13): fr-keepout-v23 had its line_gain yes; rule A read "promote pending hidden test";
October had 1 of 4 hidden-test runs left; the placement put-up rule (joint-search-v2 or placement-v4 first) waits for
runs 2 and 3 of the search on place-v2.

**Rule 1: one run, two uses, one of them not yet decidable: fix a rule keyed to the pending verdict; do not spend, do
not ask.** Compare what each choice delays in its worse branch. Spending now on the smaller step (router fix, +.0099 on
dev-v2 from one board) would push the larger one (grid .598 to about .92 on place-v2) to November in the branch where
placement-v4 is put up, and gains nothing in the other branch (the search needs no run). **Why:** runs are 4 a month,
one per decision, and a hidden run blocks all routing for about 2.5 h while a run series waits. **How to apply:** write
the rule on the bead of the pending verdict and in Next before the series' data exists, with the stop branch ("the
next PLAN decides, no call"); a [human] line "No answer needed" that still lists the options (leave it; spend it now;
a fifth run), with "if you don't answer, (1) holds".

**Rule 2: before asking whether an earlier yes of the human covers another version, read the answer verbatim.**
`git show <answer commit>` piped to rg "answer from the human": it read "for the search method only". So placement-v4's
promotion needs its own not-worse run and the question is not asked a second time.

**Rule 3: size a default-off router fix on the other suite from the builder's proof table, no routing.**
runs/builder/grid-v23b/r3.json = list of {suite, board, stopped, stored_after [shorts, open, errors], on, off, status,
open_gain}. The placements behind it are named by matching stored_after's open with `tiers.detail.unconnected_legal` of
a stored run's rows (it equalled placement-v4's run 1). Connections of a board = open / (1 - T2_legal_completion).
Result: +.0103 mean T2 on place-v2, +.0023 without one board. Say beside it that it reaches the end-to-end result only
through a pin change (a release, the human's, every placement bar re-run), so the promotion question comes first.

**Other facts**
- `git show --stat HEAD` with only registry/tokens.jsonl = the cut attempt changed nothing: start from the checklist.
- Bash refuses a heredoc python script that has braces next to quotes ("Contains brace with quote character"): Write
  the script, then run it. A heredoc with only plain prints passed.
- At most 3 tasks: the builder's in-progress step, the Referee's in-progress step, one new builder task (P1) for the
  next cycle; a second reading I wanted (the fix's worth) I did myself from stored files in 2 calls.
- Cost: about $2.3 of $4, 20 calls; the 60 KB STATUS and the 350 KB ledger were read by line cuts and rg only.

Related: [[plan-hidden-run-order-after-gate3]], [[hidden-test-planning]],
[[plan-wait-cycle-tool-of-verdict-after-next-and-put-up-rule]], [[plan-resume-after-cutoff-and-bead-id-from-json]].
