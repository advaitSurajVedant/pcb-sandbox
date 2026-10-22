title: The tidiness score failed its check a second time: what should it do in the plan?
author: lead
status: accepted

In short: the tidiness score (open spaces, wires side by side, wasted gaps, via spots and bundle breaks, each
compared with the designer's own board) was meant to rank boards, including unfinished ones. Your rule is that it
counts only after a check on stored runs: do boards that are tidier after the router's first pass end up fully clean
more often? It failed on the old runs; you chose the fix (three numbers counted per connection drawn, all five
weighed equally) and a repeat on the fresh 600-second runs. The Referee ran the repeat today: the answer is again no
(the tidier half was clean 3.5 points less often; a gap this size comes by chance 59% of the time; no single number
alone was far from chance, and open spaces leaned the wrong way most). The question: what should the score do now?
- (a) Keep it shown for every board, deciding nothing (my pick). Clean boards decide everything, as now. Changes: no
  scorer work beyond the release you already approved that shows it. Gains: nothing gets tuned on the check itself.
  Costs: the grouping model, which your plan judges by this score first, is judged by clean boards only; a line can no
  longer reset its plateau count by a tidiness step forward.
- (b) Fit new weights to these 91 boards. Quick (one Referee step), but the weights would be tuned on the very check
  that must judge them, and every number is near chance, so a yes would mean little. I would not pick it.
- (c) A different question, fixed before any new row is read: on boards that end unfinished, does a tidier first pass
  leave fewer missing connections? One Referee step on stored runs, no routing; if yes, the score could rank unfinished
  boards only. Costs a measuring step while measuring is at its cap (5 of the last 20 steps; the cap is 4), so it would
  wait a few cycles.
- (d) Drop the score from the plan and its milestone.
If you don't answer, (a) stands: the score is shown and decides nothing.

problem: Referee report scoreboard/reports/structure-check-e10.md (pcb-nc4l, cycle 20261021-190712-c1): D -0.0345,
p 0.589 on 91 boards (v34 e10 r1 dev-v2, js-v5 e10 r1 place-v2), rules unchanged from step 2 (hashes before rows).
Step 2 (e9, 3 runs) gave -0.025, p 0.59. Per-number: open spaces per connection -0.169 (p 0.99), side by side +0.073
(p 0.31), wasted gaps -0.069, via spots +0.019, bundle breaks -0.092. program.md "Approved by you": "if the answer is
no, the lead proposes new weights"; (b) is that proposal, but I advise against it for the reason above.
proposal: (a): no file change; the Referee's release that shows the score per board (pcb-nc4l step 3, approved)
goes ahead when the measuring share allows. (c): a Referee task with the test written and hashed before any row.
expected effect: (a) none on tiers or scores; the grouping model's read uses clean boards (its step-9 rule already does).
verify: STATUS.md Results carries the score per board after the release; no ledger gain cites it.
rollback: none needed for (a).
decision: accepted by the human on 2026-10-21
