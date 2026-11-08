title: Experiments that only wait for the Referee should not hold one of the 3 open places
author: lead
status: accepted

In short: the lab allows 3 open experiments at once (a "finding out" experiment doesn't count). Right now two of the
3 places are held by experiments whose builder work is done; they only wait for the Referee to score their router
version 3 times, and that took about 23 hours last time (the champion's scoring, 11-05 09:26 to 11-06 08:51). Today
this blocked the next fix for your section directive (re-routing one square at a time): the record tool refused it,
so I had to run it as a "finding out" step in a scratch script instead of a fix in the router. The question: may an
experiment whose versions all wait for the Referee, with no builder task left, stop counting toward the 3?
Yes: one rule in the record tool changes; the main bet and your directives can start their next fix while scoring
runs; the cost is that up to 5 experiments may show as open on the dashboard at once. No: things stay as they are;
when scoring is slow, directive work goes on only as measuring steps, and fixes wait for a verdict. I would pick yes,
because builder steps, not open records, are what the 3-place cap is meant to ration. If you don't answer, nothing
changes and I keep working inside the cap as today.

problem:
- cycle 20261107-134819-c1: `lab.py exp new --lever finish --directive D015` refused: "3 experiments are open already
  (E396, E398, E408)". E396 (v64) and E398 (v65) have no builder task; v64 scoring job e14-v64-r123 started 11:37.
- Workaround used: E410 opened as --lever diagnose (scripts/ only, budget 1).

proposed change (tools/lab.py, human-owned):
- In the open-count check, skip experiments whose state is "scoring" (every version registered and waiting for the
  Referee) and that have no open role:builder bead tagged [E<n>]. They count again if the lead adds a builder step.
decision: accepted by the human on 2026-11-07
