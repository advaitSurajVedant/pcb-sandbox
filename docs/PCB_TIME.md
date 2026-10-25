# pcb 8.2: time per board (the time plan, approved 2026-10-25)

## What was wrong
- Every board got the same time, about 10 minutes for routing, from a tiny one with 14 connections to Aleste with 1652.
- The large boards all ran into it: Router v40's large boards stopped at 548 to 578 seconds (its 600-second cap), and
  in its runs 416 of the 694 open connections (60%) still had a free path: room existed, the router just stopped. On
  Aleste alone: 366.
- Inside the router, stages had fixed seconds too (a reroute pass at most 120 s, 40 s per connection in the fallback, a
  2-minute rip-up try), so even more time wouldn't have reached the stages that need it.
- The Freerouting step's settings, its time limits included, were frozen with 8.0, so no experiment could fix this.

## What changed
1. Each board gets 3 seconds per required connection, at least 10 minutes and at most 2 hours (Aleste: about 83
   minutes); placing and routing twice that. It is a ceiling: a board that's done stops at once. A new scoring release
   (e13) puts it in; the champion is scored again under it.
2. Inside a router every time limit is a share of the board's budget, and a loop stops when it stops making progress,
   not on the clock. The time settings are unfrozen; Freerouting's other settings stay frozen.
3. The autopsy tells the two kinds of "free path" apart: on a board that used its whole budget it is time; on one that
   stopped early it is the router quitting while it could do more.
4. pcb no longer pauses when Claude's login on the PC expires: it waits, says so on the dashboard, and goes on by
   itself once you log in again (pcb login).
