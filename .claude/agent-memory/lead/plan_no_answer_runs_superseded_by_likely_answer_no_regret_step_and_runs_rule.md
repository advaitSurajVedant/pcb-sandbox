---
name: plan-no-answer-runs-superseded-by-likely-answer-no-regret-step-and-runs-rule
description: PLAN while a release question waits on the human and the Referee's next job is a long run series that the recommended answer would throw away - one no-regret step first, then a runs rule keyed to the answer, and a timing line for the human
metadata:
  type: feedback
---

PLAN c20261013-112236: the track-width question (4 letters) was with the human, no answer; the Referee's next job was
3 runs of joint-search-v3 (about 7 h) that stand only under letter 4A, while both roles recommend 4C.

Give the Referee's one step to work that every answer needs (here: the per-net limit table of all four suites from the
INPUT side, frozen tool with controls), and fix a RUNS RULE in the same PLAN so the next PLAN applies it without a new
decision: no answer or the surviving letter = the runs start; a superseding letter before run 1 = not started; a
superseding letter mid-series = finish the wave in progress, no further wave.

**Why:** the REVIEW had pushed the decision to the PLAN; pushing it again each cycle is an open-ended wait. One
no-regret step costs one short cycle; after it the Referee has nothing every answer needs, and I had told the human
"measuring goes on without an answer". A scarce human-budgeted resource behind the same question (October's last
hidden-test run) gets its own hold line: not spent while the question is open, the human is asked first.

**How to apply:**
- Ask of the planned runs "under which letters do the rows stand" from the Referee's handoff, not from my question's
  text (4B also re-runs the placement suites: the pinned router changes).
- The no-regret step should also count the cost the human is deciding on (here: how many boards' rule files 4C changes)
  and state before the counts what I do with them.
- Tell the human the timing in a [human] line "No answer needed beyond question N": when the runs start, what each
  letter does to them. Keep the question lines byte-equal ({CARRY:prefix} in next.md, assert one hit and `l in old`).
- Fix a stale clause in STATUS Now by exact string replace with a count assert, never a rewrite.
- Cost: about $2.3 with one new spec. runs/lead/plan-112236/apply.py has --dry (no bd call, no write) and creates the
  bead, notes, Next section, ledger History line and plan record in one run; reuse it.
- Shell: `python3 -c` with newlines joined to another command by `;` is refused ("multiple operations"): Write + run.

Related: [[plan-referee-step-request-before-runs-and-pad-join-check]], [[plan-no-answer-idle-builder-check-option-from-stored-output]].
