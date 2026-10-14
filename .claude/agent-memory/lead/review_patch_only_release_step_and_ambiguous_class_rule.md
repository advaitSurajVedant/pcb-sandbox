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

## 2nd use: REVIEW c20261013-143923 (the track-width patch, S3 mine; a builder trial whose routes never ran)
- S3 for about $1.3: sha256 + `git apply --numstat` and `--check` + `git status --short eval/`; recount the Referee's control jsonl
  with my own script (every summary number); Read the patch by offset (`rg -n '^diff --git'` gives the ranges): the scorer part, the
  PROTOCOL section, the functions the scorer calls. Say what I did not run again (tests, export) and did not read.
- A plan step 'S3: check + release request' means I write the request in the same REVIEW (comms/rfc/, status open, `bd create
  "RFC: ..."`): one yes/no question naming the sha256. An independent open question (hidden boards) stays on its own [human] line.
- When the Referee's check kills the default I had announced for a human question: withdraw it in the line itself, ask again without
  the dead option, and take as the new default what the patch does by itself (read that branch first).
- A builder handoff 'routes started in background': look for the per-route log files, not for results. None = nothing ran; a job
  started as a step ends leaves nothing. Count the minutes (routes x timeout) for the PLAN.
- Trial input against release files: not byte-equal can be form only (escaped or plain net patterns, class priority). Settle it with
  pcbnew on COPIES in my own folder (/usr/bin/python3 has pcbnew; ns.GetEffectiveNetClass(net).GetTrackWidth()): 9 boards, seconds.
- Bash refuses `cat a; echo; cat b` with relative paths after cd, and pipes into awk: use Read, or && chains of rg and python3 file.py.

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [REVIEW of a PATCH ONLY release step; 2nd use: my check of a patch (S3) + the request to the human in the same REVIEW](review_patch_only_release_step_and_ambiguous_class_rule.md) — trial routes that never ran; trial input vs release files via pcbnew
