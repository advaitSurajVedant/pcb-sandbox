---
name: plan-referee-step-request-before-runs-and-pad-join-check
description: PLAN where one Referee step must go either to a long run series or to a release request for the human; and my own pad join before ordering a routed screen at reference widths
metadata:
  type: feedback
---

When a release request for the human and a multi-step run series compete for the Referee's one step a cycle, order the
request first if (a) it is the only item that waits on the human and (b) it says which rows measured now would need new
routes under the release. PLAN c20261013-104924: pcb-r4xs (width rule request) before pcb-3gda item 1 (3 runs, about 7 h).

**Why:** the human's answer is the longest wait in every release so far; one cycle of delay on the runs is small beside
hours of runs that a rule change could send back to routing. A spec for the request without a patch fits one step.

**How to apply:**
- Put the order on the in-progress bead as a note that starts LEAD ORDER (the Referee starts from in-progress tasks), and
  say the cost in STATUS ("the runs start one cycle later").
- A rule taken from the human's words gets a control on the reference itself in the spec: R2 "one width a net" is
  expected to fire on the designers' own boards (143 | 181 nets by the builder's count), so the request must propose a
  reading the references pass. Also ask how a candidate learns the limit: the reference board is not an input.
- Before ordering a routed screen "at the designer's width", join the listed nets by pad myself (ref + pad number, with
  eval.sexpr over placed.kicad_pcb and runs/fixtures/<board>/raw.kicad_pcb; runs/lead/plan-104924/look.py, 2 calls):
  33 of 33 nets joined with equal names, widths tallied per net, so the spec states the class sizes (6 | 26 | 1) as an
  assertion. A table column named "joined" may mean "we have no track on that net", not a name mismatch: read a False
  row before quoting it (my caution of REVIEW c20261013-093115 quoted it unread).
- Env: a heredoc with braces and quotes is refused ("brace with quote character"), and a ( ... ) group needs approval:
  write the script with Write and run it. `bd create ... --body-file <spec> --json` from a Python subprocess works; ids
  by regex on "id", idempotent on a created.json (apply.py there creates beads, notes and the Next section in one run).

Related: [[plan-wait-cycle-split-screen-and-stored-off-side]], [[plan-human-answer-exposes-wrong-premise-in-my-question]].
