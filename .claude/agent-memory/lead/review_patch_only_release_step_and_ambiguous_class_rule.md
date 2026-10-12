---
name: review-patch-only-release-step-and-ambiguous-class-rule
description: REVIEW of a Referee release step that ended PATCH ONLY on my own stop rule, with rule text changed after a first measurement, beside a builder word that flips on one reading of my class sentence
metadata:
  type: feedback
---

Two of my own spec sentences decided this cycle's outcome, and both were written without a dry run.

1. A stop rule about a test file ("change only the PLACEMENT name list" in eval/tests/test_p1_release.py) could not pass: the test body pins 15 names and p1's release bytes. The Referee stopped at PATCH ONLY and spent a step.
   **Why:** I wrote the rule from the file's name lists, not its assertions. The precedent (the HIDDEN tuple joined to EXEMPT) was 5 lines away.
   **How to apply:** before a spec constrains how a test file may change, `rg -n 'assert|EXEMPT|len\(set' <file>` and name the mechanism the last release used.

2. A class sentence ("CUT: fewer than 2 trials have a value") had two readings: record entries with state 0 among them (word SEARCH-PARTLY, n 15) or trials besides state 0 (n 2, NOT MEASURED).
   **Why:** joint-search-v2 routes state 0 and icm4 as a pair and reaches spread0 / spread3 only with time left; at budget 300 that is 2 valued entries on 18 of 20 open pool boards.
   **How to apply:** a class rule names the record's key (`trials[0]` = state 0) and says whether state 0 counts; run it on one stored record.json at the PLAN. At the REVIEW compute the word under both readings and write which one I take.

Rule text changed after a first measurement (a suite's selection rule, no score in view): judge each change by (a) whether it moves the code toward the wording the human accepted, (b) which boards it moves and whom that favours (here 3 of the 6 restored boards were among the 5 hardest), (c) stored witnesses: per-type counts in input_drc.json (KiCad's cap is 199 per type; severity; membership in metrics.POLICY) and a scored row (`T3_drc_errors` in a confirm row). Then: my word as a lead note on the task, and a "no answer needed, object before the RELEASES line" bullet for the human with the count that changed (36 -> 35).

Recipe that worked in 14 calls (about $2.3): check.py (recount + `git archive HEAD eval` into a tempfile dir under TMPDIR via tarfile, `git apply --check` / apply with cwd = that dir, the new patch with each waiting patch in both orders AND after each waiting patch applied first, cmp against the scratch worktree, pytest by sys.executable with cwd = the scratch tree) then apply.py (STATUS lines by index with startswith asserts, ledger note by list insert under the `### <line>` heading, `bd note` by subprocess list args), both written by Write. Refused forms: Read of a file under TMPDIR (save bd output under runs/lead/ instead), `for f in ...; do ... $f` ("simple_expansion"), a multi-statement `python3 -c` followed by other commands. See [[review-path-patch-request-and-time-measure]], [[plan-waiting-patches-and-reversed-null]].
