---
name: plan-human-answer-exposes-wrong-premise-in-my-question
description: PLAN where the human's answer to a [human] question showed that one sentence of my question was false (a stored builder table already held the fact), beside a repeated request for a human-only file and a Referee order flip
metadata:
  type: feedback
---

Before a [human] question says "we cannot see X" or "X is not known", search what is stored: `bd search "<noun>" --status all`, `rg -l <noun> scripts runs/builder/*/README.md`, and `ls runs/fixtures/<board>`.

**Why:** PLAN c20261013-093115. My width question told the human the designer's routing was removed from every copy. The human answered "use the original board's track sizes as the minimum". The designers' boards had been in runs/fixtures/<id>/raw.kicad_pcb since pcb-bouu (2026-10-11) and its boards.tsv read NARROWER 41 on the very board of the question. Two builder measures and one day went to options the designer's file would have ranked at once.

**How to apply:**
- Own the correction in the reply's first lines ("that was wrong, the fault is mine"), then the fact read now (segment widths by a line-wise regex: old KiCad 4 files have one segment a line and no uuid; a DOTALL regex found 1 segment), then what is not checked.
- A human answer that states a testing rule is not yet an evaluator rule: write my reading as numbered rules, order a no-routing table of what the rule flags on stored results (words and consequences fixed before the data), then the Referee's release request. Say that nothing is rescored before their yes.
- The same request for a human-only file a second time (dashboard patch): same answer, no attempt, but lead with "it needs one command from you", re-run the dry check, and add what is stale on the page (check.json's entries by suite and version) with a rebuild task.
- Referee order: when an answer makes a version's own runs the long pole, its ruling item (no route, lead rules at the REVIEW) goes before a no-routing reading that is on no promotion path; notes on BOTH beads, priority raised, the in-progress bead says it waits.
- Shell: compound commands with `cut ...; git apply --check` are refused; run `git apply --check --stat <patch>` alone. About $2.6 and 20 calls; specs and all side effects through one apply.py with anchors asserted before any bead is created.

Related: [[plan-job-ended-human-says-apply-patch-and-load-fact]], [[plan-human-dashboard-request-data-page-then-patch]], [[plan-after-human-answers-all-lines]]
