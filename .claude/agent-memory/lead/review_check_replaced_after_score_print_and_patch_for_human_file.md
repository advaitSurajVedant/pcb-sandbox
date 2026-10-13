---
name: review-check-replaced-after-score-print-and-patch-for-human-file
description: REVIEW of a Referee run whose one failing completeness check was replaced after the score was printed (ruling left for me), beside a builder patch for a human-owned file
metadata:
  type: feedback
---

A check replaced after a score print is accepted only on a recount that does not use the replacer's tool, is stricter than it in at least one place, and comes with a freeze for the runs still to come.

**Why:** At c20261012-163527 run 1 of 3 (a run split over two Referee steps) failed the version tool's one-commit check, which no two-step run can pass. The report had already printed mean T2 and clean; the Referee then wrote 8 split checks and left the ruling to me. The contradiction was visible a cycle earlier: I had accepted the split ruling without reading the report tool's check list against it.

**How to apply:**
- When I accept a ruling that says when a run counts, rg the report tool's check names at THAT review and ask of each: can a run of this shape pass it? A check that cannot is fixed before the run ends, not after a print.
- Ruling on a replaced check: (1) is the criterion older than the score (written and accepted before the data)? (2) recount each condition by my own script from records, git ids and hashes, never rows; add what the replacer left out (all first-half files, not only the counted ones; router/, scoreboard/tools, data ids beside eval/). (3) Write what the ruling cannot exclude. (4) Conditions: tool frozen by sha256 for later runs, "a failed check reads as failed, no check after a print", the verdict's rules state the order of events. Same words on the bead, STATUS Now, Results row, ledger note, and in plain words for the human.
- Patch for a human-owned file: beyond `git apply --check` and hunk ranges, rg every removed id in the target (uses outside the removed lines break the page), Read the guard above a new route, and look for what the builder could not test (here: frame-blocking response headers; none).
- A record's "check" entry is overwritten at each step start: the half copy holds step 1's.
- Edits of STATUS and the ledger: one script with every anchor asserted, `--dry` first. 25 tool calls took 7 minutes. Related: [[review-half-run-split-over-two-steps-and-page-for-human]], [[review-ledger-surgery]].
