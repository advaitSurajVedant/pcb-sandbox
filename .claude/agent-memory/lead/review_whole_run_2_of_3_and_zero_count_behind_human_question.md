---
name: review-whole-run-2-of-3-and-zero-count-behind-human-question
description: REVIEW of run 2 of 3 of a scored series (one run, no verdict) beside a builder count whose word is a zero on the suite that decides, with an open [human] question that cites the count; reusable record-read script, recount from the table's own columns, upper readings sized against the threshold, which sentences of the [human] line to change
metadata:
  type: feedback
---

REVIEW c20261013-014100 (2026-10-13): pcb-n4o3 run 2 of joint-search-v2 on place-v2 done; pcb-7a12 read NO-WIDTH-REACH (dev-v2 0, place-v2 40).
Follows [[review-screen-pass-checks-with-control-and-half-run-witness]] and [[review-half-run-split-over-two-steps-and-page-for-human]].

**Rule 1: a whole run of a split series is read with one script, already written.** `runs/lead/review-014100/look.py` (change RUN, C1, C2, the
report path) prints 20 lines: pre readings reduced and compared (also with run 1's pre-1), after-wave readings, post anomalies only, the half
copy, my sha256 of the witness's files (paths are relative to `runs/eval/<RUN>/place-v2/`), git ids of the main-tree paths at both step commits,
report check names against run 1's, scalars that differ from run 1's. Then `git diff -U0 <step commits> -- scoreboard/tools scoreboard/tests`:
the Referee's config entries per run are expected, check logic is not. **Why:** I spent about $0.35 re-reading run 1's script and its JSON output
before writing this one. **How to apply:** never cat an old look*.json; open the script only if a key failed.

**Rule 2: a zero word is recounted from the table's own columns, after reading the rule in the script.** My first tally guessed the rule from
the column names (sign of the gap) and told nothing; `rg -n "<CLASS>|def classify"` + a 40-line Read gave it (gap under the clearance at the rule
width, not at the minimum; width difference above .01). The recount's control that must fire is the other suite's known count (40, 0
disagreements). **Why:** a zero on the deciding suite is what a classifier that read nothing would also print. **How to apply:** besides the
recount, size every way the zero could be wrong against the word's threshold: entries classed out by a side rule (one pad end + a track stub),
entries above a report cap (kicad-cli lists 499), each as R = n / required / boards, and say "the word hangs on neither" only when their sum
stays under it.

**Rule 3: when a count lands behind an open [human] question, change the sentences of the question that promised it, at the REVIEW.** Two
replacements inside the [human] line (the count's result in plain words; "the count still runs" to "is done"), marked with the review's date,
plus what a yes now means under the consequence fixed before the data (here: no build at once). The PLAN rewrites the option's cost.
**Why:** the human decides from that line and may read it before the next PLAN. **How to apply:** only facts and the already-fixed consequence;
no new option, no new pick.

**Other facts**
- Rows of a series stay unread by me until the verdict's rules are hashed; the report's printed scalars are quoted as "one run, no verdict".
- Bash here: `cd X && jq ... relative/path` is refused (use absolute paths); a heredoc that holds braces with quotes is refused (Write the
  script); `$f` in a for loop with jq --arg is refused. One atomic apply.py with an assert per anchor wrote STATUS, ledger, archive and detail.
- Token report is "once a day": a REVIEW that ended after midnight has already run it for the date.
- Cost: about $2.4, 30 calls.
