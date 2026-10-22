title: May the router add its own copper pours (filled copper areas) that the starter board lacks?
author: builder (filed); lead (plain summary and recommendation, REVIEW c20261021-173011-c1)
status: accepted

In short: on some boards the router cannot make a few power connections because they sit among a chip's closely
spaced pins, and other nets' pads and wires leave no room for a wire. The designers of those boards joined those
connections with a copper pour (a filled copper area), which our starter boards do not have. The builder found that
one added pour finishes one more large board (mppt-2420, a charger board) with no new rule errors (the builder's
numbers, not yet the Referee's). But the scorer's check that the board was left intact counts any copper area that
is not in the starter board as a change to the design, so that board scores as void. The question: may the router
add its own pours? (A) Yes, under conditions: the pour is on a net the board already has, lies inside the board
outline and outside keep-out areas, and passes the same rule checks; the scorer fills it itself instead of trusting
our fill. Gains: maybe 1 more large clean board on the routing suite now, and a way to make the power connections
designers usually pour (5 of the 6 stuck ones on the two boards studied). Costs: one scorer release (about 2 Referee
steps, then your version bump) and 1-2 builder steps to build the pour as an option that is off by default; past
scores do not change, since no version so far adds a pour. (B) No: nothing changes; those boards stay unfinished,
and the current router work (routing groups of wires together, plus our own finishing step) takes its last protected
step and most likely ends with no new version. I would pick (A): a pour is ordinary copper that designers use for
power nets, your rules already count the designer's own pours, and the conditions keep the design itself untouched.
If you don't answer, (B) stands and the builder moves on to the grouping model.

## Builder's summary (as filed)
Closing the last power-net open on one large board (mppt-2420) works with a single copper pour, but the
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
decision: accepted by the human on 2026-10-21
