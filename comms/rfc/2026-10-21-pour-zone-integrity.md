# RFC: may our output add a copper pour (zone) the starter board lacks?

In short: closing the last power-net open on one large board (mppt-2420) works with a single copper pour, but the
scorer's integrity check rejects any zone the starter board does not have, so that board would score as illegal.
Question for the owner/lead: should an added pour (zone) count as legal copper? Option A: yes, allow added zones whose
fill stays inside the board and obeys the rule set (costs: an eval change and a new T0 rule; gains: maybe 1 large clean
board now, more later since designers poured 5 of the 6 stuck power opens). Option B: no (nothing changes; those
boards stay unclean). I would pick A only if the program.md goal contract lets a pour count as "copper that makes the
connection", which its Goal contract already says for the designer's own pours. No answer: option B stays.

## Evidence (builder numbers, informational)
- runs/builder/pcb-bcw0/step5.json. mppt-2420: +3V3 pour on Top closes the open, 0 new errors, 0 shorts; the scorer
  reports integrity diff "zone ... added in routed" (eval/integrity.py).
- Other 8 close boards: pours close 1 more open on ponchoeduciaaiot only; pwm-2420 stays at 5 opens (other nets' wires
  cut the pour), others have no power-net open.
- Not built: the --power-pour switch (step 5 part 2), because it cannot score as legal today.
