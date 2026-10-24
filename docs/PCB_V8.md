# pcb 8.0: why the lab changed (approved 2026-10-23)

## What went wrong
- Progress stalled. The router went from 32 to 43 clean boards on Oct 15 and 16, then gained 2 boards in the week after,
  partly from scoring changes. Placement hasn't moved since Oct 17.
- The same thing was tried again and again. Router v37 to v46 were small changes to one Freerouting step (time limits,
  retries, trims), while the plans asked for bundle routing.
- The owner's advice got lost. It arrived as prose; the lead rewrote it into "method lines", and a rulebook of plateau
  windows, park clauses and measuring caps decided what ran: 46 parks and 26 reopens. The neural net never started,
  because every plan put it behind something else.
- Planning cost more than building: the lead re-read about 150 KB of notes at every step and took about half the spend;
  the builder took about a tenth. On Oct 17 to 19 nearly every step hit the usage limit.

## What changed
1. The owner's messages are directives (lab/directives/), answered at the next PLAN with a reading and a plan; none is
   parked or narrowed; only the owner closes one.
2. All work is an experiment (lab/experiments/) with one idea, a check and a budget; tools/lab.py refuses ideas close to
   past ones unless they say what is different, and every experiment ends with a verdict and a lesson.
3. Every version has a map (lab/versions/): its stages, loops and settings, and its parent. The dashboard draws it and
   what changed, with the boards it gained and lost.
4. The rulebook is short: "Direction" and "How we work (8.0)" in program.md; the method ledger is archived in
   docs/before-8.0/. A cycle is PLAN, builder, Referee: the review is part of the plan.
5. The Freerouting step is frozen (bug fixes only). The learning bet starts now, beside the bundle core.
6. pcb paces the day's spend so the run slows down instead of stalling at the usage limit.
