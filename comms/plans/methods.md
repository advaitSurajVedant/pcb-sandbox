# Method lines

The lead's ledger of the routing methods being tried. The rules are in program.md ("Method direction",
"Plateau and pivot rules"). The lead reads this at every PLAN and updates it at every REVIEW. The session
briefing, `pcb` and the dashboard show the table, so keep it first in the file, with one row per line.

| line | status | since gain | builder steps | best (release, suite) | next |
|---|---|---|---|---|---|

- status: active (gets the main builder budget) · small changes N/4 · exploring (gets the next line's share, in
  blocks) · queued · parked · retired · pinned (you asked to keep it going)
- since gain: builder steps without a gain against the line's plateau window, e.g. "3 of 9 steps"; for a new line,
  its next gate instead, e.g. "gate 1: 2 of 3 steps"
- builder steps: all builder steps spent on the line so far
- best: the line's version at its last gain, with its release and suite (real-board numbers first)

## History
Newest first, one bullet each: "- <date> <cycle>: what happened" (opened, gain, plateau, gate, parked, reopened,
retired).

## Notes per line
One short section per line: hypothesis, its gate 2 milestone, its record (gains and counted steps, for the plateau
window), the small changes tried, and for a parked line its post-mortem and reopen condition.
