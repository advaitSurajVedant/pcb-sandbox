---
name: review-sum-word-from-stored-logs-and-run1-of-3
description: REVIEW of a builder [measure] whose word is a sum of per-board projections from stored Freerouting logs against a margin, beside run 1 of 3 of a version on a new suite; which checks paid and two traps
metadata:
  type: feedback
---

REVIEW c20261012-053748 (pcb-1kwl word TIME-BOUND, P .013098 against .010; pcb-jy5i step 1). Cost about $2.0 of $4, 11 calls.

**Rule 1: for a word that is a sum over boards against a margin, print (a) every board whose removal flips the word and (b) the raw per-pass series of exactly those boards.** The recount from table.tsv only proves arithmetic. The series showed what the table hides: OpenHardwareExG's projection was capped at its whole open count (45) while its last pass closed 0 (103, 73, 56, 52, 44, 44), and "t_last_drop at the stop" on TMC261 was a swing (66 to 80), not progress.
**Why:** the consequence was fixed at the PLAN (a 540 s routed trial), so the REVIEW cannot change the word; what it can give the human and the next PLAN is what the word rests on and an expectation written before the trial (under Risks, never how a miss "should be read").
**How to apply:** add one side reading that removes the suspected artifact (best count so far in place of the last pass line: P unchanged, so swings do not carry the word) and say so. Join the Referee's same-cycle run rows on the builder's boards: they are a free third 300 s sample (open = conn x (1 - T2)); routes of one version lay up to 10 connections apart on one board, which is the yardstick the trial is read against.

**Rule 2: when a Referee run on a new suite will be compared with a bar, diff router/ and eval/ between the run's tree and each bar run's tree** (report json `tree.commit` is a list; `git diff --name-only <c> <tree> -- router eval`). Empty on all 3 here. Then tell the next PLAN that the builder's step must not edit router/ while runs 2 and 3 are pending, and put the guard on the Referee's bead by a note.

**Traps:**
- My own Freerouting log reader: the OWN stop line is "pass #N has not improved by more than ... (K items still unconnected)", so it also matches "pass #". Test the stop patterns BEFORE the pass pattern (first run: 9 of 16 rows "differed"; one extra call).
- place-suite rows.jsonl is in wave order, not suite order: compare id sets (the report's rows are in suite order).
- Bash refused `awk -F'|' '{for...}'` inside a chain: write look.py at once for cell-by-cell prints of a ledger row.
- apply.py in one run: a regex for a line-5 head segment with a length bound (`len(m.group(0)) < 420`), asserts on the headings' indices AFTER the insert, the [human] lines' sha before and after, `datetime.now()` for "written HH:MM".

**Counts:** a [measure] with no line and a Referee run of the line's best count on no line; one History line ("no change"), the row's next cell, one note under the line. Related: [[review-class-table-word-one-flip-and-remeasure]], [[review-threshold-word-trial-and-floor-publish]], [[plan-active-line-without-next-step-stage-clusters]].
