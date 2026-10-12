---
name: review-screen-word-parts-close-only-together
description: REVIEW of a no-routing screen whose fixed consequence names "the parts the single-part replays show closing" when parts close a board only together; room of the ordered version against the gain rules; Bash heredoc refusals
metadata:
  type: feedback
---

REVIEW c20261012-114509 (pcb-2cs8, FIX-CLOSES; pcb-x3di, two scorer rulings). What to repeat and what to avoid.

- A consequence clause that picks a version's parts from single-part replays breaks when parts close a board only
  together (rgb-strip: ARC, HOLE, MASK alone 11 open each; all three 0). I ruled the flag = the combination the
  no-worse screen ran, and wrote it as a departure after the data in STATUS, ledger History, the line's next cell
  and the handoff.
  **Why:** the pair replays were not in my spec, so the letter (ARC alone) would have ordered a version that leaves
  the larger place-v2 share open, and any other subset was never screened for no-worse.
  **How to apply:** at the PLAN, a screen with N switchable parts fixes its consequence as "the version carries the
  combination that the no-worse screen ran"; single-part and pair replays are there to explain, not to select.
- My expectation "below .10: a .02 clearance between pads leaves no legal path" was wrong (.2821). A used clearance
  is not a count of free cells. **How to apply:** say an expectation only from a count; else write "no expectation".
- Before the PLAN orders the version, write its room against each gain rule from the stored scored rows: share on
  the board / boards in the suite. Rule 1's margin is min(.01, a quarter of what is left to 1.0) above the LINE'S
  BEST (.00875 above v22's .9650, not .01). One board's +.43 on 56 boards is +.0077: under rule 1, enough for rule 3.
  A place-suite share through the inner router needs a release of the pin (program.md line 76): say so, do not ask
  before a Referee result exists.
- A screen run on boards picked for their losses says nothing about boards that close today: the registration rule
  needs a no-worse count over the whole suites (new obstacles can cost a path).
- Recount of a Referee ruling with a counterfactual mean: zero the flipped boards' T2 in each stored run and take the
  mean of the 3 run means (matched to 6 places); its verify.py --check is run beside, not instead.
- Tool facts: Bash refuses heredocs and python -c bodies that hold braces with quotes or shell-like expansions
  ("Contains brace with quote character", "Contains expansion", "Parser skipped input"). Write the script with the
  Write tool under runs/lead/<step>/ and run it: 2 calls. STATUS and ledger surgery the same way: one apply.py with
  every anchor asserted (startswith / count == 1) before any file is written; old lines appended to the archive.
  Related: [[review-ledger-surgery]], [[review-registered-fix-version-and-bar]].
