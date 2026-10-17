# Provisional champions (approved 2026-10-16)

## Why
A promotion needed the hidden test's "not worse", and the hidden test runs at most 4 times a calendar month. October's
runs were used up by mid-month, so from 2026-10-11 nothing could be promoted: Router v34 makes 43 of the router test
set's 56 boards clean (clean in all 3 runs, rules e9) while the champion, Router v21, makes 32; and the placement suites
kept routing every placement with v21, so placement was judged with a router 11 boards worse than the best one.

## The rule now
1. A confirmed gain (program.md, Plateau and pivot rules) promotes at once. scoreboard/champions.json marks the new
   champion "provisional" and keeps the last champion the hidden test confirmed beside it.
2. The placement suites' pinned inner router moves to a new router champion the same way: placement is always measured
   with the best router we have.
3. The hidden test still runs at most 4 times a calendar month, one run per decision. Each run checks the newest
   provisional champion against the last confirmed one; one run covers the provisional champions before it.
4. "Not worse" (no fewer clean boards, no more T0 or T1 failures) confirms it. A no rolls the line back to the last
   confirmed champion, the pin with it, and the versions promoted since are screened again against that one.

## What changes on the dashboard
Results and the Boards tab show the champion with "provisional" beside it until the hidden test confirms it.
