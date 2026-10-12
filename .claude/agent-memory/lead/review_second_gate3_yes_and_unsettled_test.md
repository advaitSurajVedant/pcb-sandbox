---
name: review-second-gate3-yes-and-unsettled-test
description: REVIEW where a hidden-test yes passes the exploring line's gate 3 beside a stored-file word that has an UNSETTLED branch; the flip test for unclassed boards, the cheap edit path, and Bash forms the guard refused
metadata:
  type: feedback
---

A stored-file word with an UNSETTLED branch is checked at the REVIEW by one question: could the boards classed
UNKNOWN or NEEDS-ROUTE reach the word's threshold. Count the boards the definition's hard conditions leave, then
strike those a stored run refutes; write the count beside the threshold.

**Why:** REVIEW c20261012-092809 (pcb-6nsn, word NO-REACH with 5 of 7 boards unclassed). "No error besides opens"
and "no REF-OPEN row" left 2 boards, exactly the threshold; one of them had its open closed by the other Referee run
on the same placed bytes (sha256 of both placed boards equal), so it was route noise and the word could not flip.
Without that one sha256 the honest word would have been UNSETTLED.

**How to apply:**
- One check.py: own near-clean set from routed_drc.json (unconnected_items; violations with severity error), the
  builder's boards.tsv against it, row counts per stage, then the "could still be" list. The handoff's row count was
  off by one (24 against 25): count rows from the table, not the handoff.
- A second gate 3 goes as the first ([[review-gate3-hidden-yes-beside-data-copy]]): same witnesses, W from the whole
  record. Before writing "the promotion needs its own hidden run", rg the ledger for the human's answers: here one
  answer (7b180e6) made the yes to better count as not worse for that line.
- The report's gate3 key may say "applied by the lead's PLAN": the ledger records the gate at the REVIEW all the
  same; the promotion and the last hidden run of the month stay with the PLAN.
- Cheap edit path that worked first time (13 anchors): anchors copied from the session-start print of STATUS and
  from runs/lead/review-092809/row.py (a ledger row by column) and heads.py (line number, bytes and head of each
  line); one apply.py that exits before writing if any anchor does not occur exactly once. No Read of STATUS or the
  ledger. A wording fix afterwards is a second small script, not an Edit (Edit needs a Read of 35k tokens).
- Refused by the Bash guard this time: awk with a for loop, `for i in ...; do bd show $i`, `D=path && ls $D`
  ("simple_expansion"), a jq select with several `or` followed by more commands, `echo =====` in zsh. Write the
  small script, or run one plain command per call in the same message.
- A human note states a threshold only with its owner: +.005 is the hidden test's bar for "better", the gain rule's
  margin is +.01; I mixed them in the first draft.
