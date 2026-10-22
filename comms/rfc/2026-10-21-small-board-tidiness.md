title: Tidier routing on small boards: may the new tidiness numbers decide which router version is kept?
author: lead
status: approved, not applied yet

In short: you asked tonight (21 October, 22:21) for routing that looks like the designers' on the small boards first:
wires in neat side-by-side runs that use the free space, fewer vias, wires bundled as much as possible, and you said
scoring must change for it. It comes up now because almost every small board is already clean (25 of 26 for the
current router), so the clean-board count can no longer tell a tidy router version from a messy one there, and under
your answer of 20:18 (tidiness shown, deciding nothing) a tidier version that cleans no new board can never become the
router we keep. I started a new router line for this today, with the main builder time: its first step measures, on
the 26 small boards, how far our routes are from the designers' on simple numbers (vias, detours, bends, wires that
keep to one direction per layer, wires run side by side, bundles of 3 or more) and renders 3 boards both ways so you
can look; its second step tests the first change against the biggest gap (for example a higher price on vias and a
preferred direction per layer inside the router we already use).
The question: once those numbers are picked, may they decide on boards that are already clean?
- (A) Yes. A router version that loses no clean board, adds no short or broken board, and comes closer to the
  designers' boards on at least 2 of the chosen numbers and is worse on none (beyond the run-to-run spread the Referee
  measures) counts as a gain and becomes the router we keep. Changes: the scorer gets the chosen numbers in one release
  (about 2 Referee steps, then your version bump); the old five-number tidiness score stays shown only. Gains: tidier
  boards are kept and built on, small boards first, then larger. Costs: one more scorer release; the risk that a
  number rewards something you don't see as tidy (you get the renders to check, and you can veto a number).
- (B) No. The numbers guide the builder's own tests only; versions still gain only by more clean boards. Changes:
  nothing in the scorer. Gains: no release, no measuring time. Costs: tidier versions that clean nothing new are never
  kept; on small boards that is almost every version.
My pick: (A), because it is what you asked for and the clean count is already full on small boards; clean boards still
come first everywhere. If you don't answer, (B) holds: the builder tunes to the numbers, and nothing is kept for
tidiness alone.
About "new leadership on the builder portion": I run this as its own line with the main builder time, which gives it
the focus you asked for; no new role is needed now (a separate builder role would be your change to the agent setup).
No other answer is needed.

## Detail
- Line: tidy-small (comms/plans/methods.md), protected 6 builder steps; task pcb-7rus (PART 1 numbers + renders, PART 2
  first lever inertness test on 2 boards). The bundle-routing line's gate is still decided by the Referee's scores
  (v37's 3rd confirm run, v38's screen under e11); the tidy line builds on whichever router is champion then.
- Numbers (builder, router/tidy/metrics.py, informational until a release): m1 vias, m2 detour (track length over the
  Manhattan spanning tree of each net's pads), m3 bends per 10 mm, m4 share of length on each layer's main axis,
  m5 side by side within 3 x (width + clearance), m6 nets in bundles of 3+, m7 nets with no via. Ratios to the
  designer's board, as the structure score does.
- Under (A): the Referee stages the 2-4 numbers with the biggest gap (each as a ratio to the designer's board) as one
  release after e11, with its spread measured on the stored runs (3 runs of v34 under e9), and the gain rule above
  for boards clean in every run; the measuring cap (1 step in 5) still applies.
- Under (A) or (B), the program.md line that lets the old five-number score decide at equal clean boards stays void
  (your answer (a) of 20:18).
decision: approved by the human on 2026-10-22; pcb could not apply it yet (Claude changed nothing: and the lead's methods file (comms/plans/methods.md), but asks for no change to either. - **Past cases:** the copper-pour RFC was a yes-answer that also needed a scorer release. Wh). It waits on the dashboard, where the human can try again; if this way cannot work, propose another.
