---
name: plan-lone-fix-fails-under-competition-place-reserved-first
description: PLAN rule when a per-net fix passes alone but fails with all nets competing (E119 in-pad vias 41/41 alone, 24/59 together) → stop, new exp places/reserves the scarce resource for all nets first; also lab.py has no `exp note`
metadata:
  type: feedback
---
A per-net fix that passes its lone-net test but loses under competition (E119: in-pad via fits 41/41 alone; full bus pass 24/59 laid, 22/60 vias refused by other nets' tracks laid earlier, 2 via-vs-track DRC errors) → stop per the pre-rule, open a follow-up that places and reserves the scarce resource for ALL nets in one pass before any track (E121: fanout first, like a designer).
**Why:** the lone test proves fit, not that the spot survives; the failure reason ("refused by other items") names an ordering problem, which a reservation pass attacks directly.
**How to apply:** read the step's refusal reasons (bus.json notlaid_reasons, via refusals); if they point at "taken by earlier nets", spec a reserve-first pass with bars on reserved count AND laid count; demand a recorded reason for every unlaid net (E119 left 21 with none).
Also: lab.py has no `exp note` subcommand; the note is `lab.py exp step E<n> --note "..."`, one call at the end. Write specs that way. `bd close` of a task blocked by an open one needs `--force`. [[plan-cap-full-main-bet-needs-slot-fold-directive]]
